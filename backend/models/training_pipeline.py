from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier


@dataclass
class PipelineArtifacts:
    model_path: str
    accuracy: float
    train_rows: int
    test_rows: int
    features: list[str]


class SolarFlareTrainingPipeline:
    """CSV-based ML pipeline for dangerous solar flare prediction."""

    def __init__(self, csv_path: str, model_output_path: str) -> None:
        self.csv_path = Path(csv_path)
        self.model_output_path = Path(model_output_path)
        self.df: pd.DataFrame | None = None
        self.feature_columns = [
            "xray_flux",
            "sunspot_count",
            "flare_intensity",
            "xray_flux_log10",
            "sunspot_flare_interaction",
            "intensity_per_sunspot",
        ]

    # 1. Load CSV data
    def load_csv_data(self) -> pd.DataFrame:
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {self.csv_path}")

        self.df = pd.read_csv(self.csv_path)
        if self.df.empty:
            raise ValueError("Input CSV is empty.")
        return self.df

    # 2. Clean missing values
    def clean_missing_values(self) -> pd.DataFrame:
        if self.df is None:
            raise RuntimeError("Run load_csv_data first.")

        df = self.df.copy()

        required = ["xray_flux", "sunspot_count", "flare_intensity"]
        for col in required:
            if col not in df.columns:
                raise ValueError(f"Missing required feature column: {col}")

        for col in required:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            median = df[col].median()
            if pd.isna(median):
                median = 0.0
            df[col] = df[col].fillna(median)

        if "dangerous_flare" in df.columns:
            df["dangerous_flare"] = pd.to_numeric(df["dangerous_flare"], errors="coerce").fillna(0).astype(int)
        elif "risk_category" in df.columns:
            df["dangerous_flare"] = (
                df["risk_category"].astype(str).str.upper().isin(["HIGH", "CRITICAL", "DANGEROUS"]).astype(int)
            )
        else:
            # Fallback label generation when the dataset has no explicit target.
            df["dangerous_flare"] = (
                (df["flare_intensity"] >= 5.0) | (df["xray_flux"] >= 1e-4)
            ).astype(int)

        self.df = df
        return self.df

    # 3. Feature engineering
    def feature_engineering(self) -> pd.DataFrame:
        if self.df is None:
            raise RuntimeError("Run clean_missing_values first.")

        df = self.df.copy()
        safe_flux = df["xray_flux"].clip(lower=1e-10)
        safe_spots = df["sunspot_count"].clip(lower=1)

        df["xray_flux_log10"] = safe_flux.apply(lambda value: float(np.log10(value)))
        df["sunspot_flare_interaction"] = df["sunspot_count"] * df["flare_intensity"]
        df["intensity_per_sunspot"] = df["flare_intensity"] / safe_spots

        self.df = df
        return self.df

    # 4. Train/test split
    def train_test_split_data(self) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        if self.df is None:
            raise RuntimeError("Run feature_engineering first.")

        x = self.df[self.feature_columns]
        y = self.df["dangerous_flare"]

        if y.nunique() < 2:
            raise ValueError("Target column requires at least two classes for training.")

        return train_test_split(
            x,
            y,
            test_size=0.2,
            random_state=42,
            stratify=y,
        )

    # 5. Train XGBoost model
    def train_model(self, x_train: pd.DataFrame, y_train: pd.Series) -> XGBClassifier:
        model = XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            eval_metric="logloss",
            random_state=42,
        )
        model.fit(x_train, y_train)
        return model

    # 6. Evaluate accuracy
    def evaluate(self, model: XGBClassifier, x_test: pd.DataFrame, y_test: pd.Series) -> dict[str, Any]:
        predictions = model.predict(x_test)
        accuracy = float(accuracy_score(y_test, predictions))
        report = classification_report(y_test, predictions, output_dict=True)
        return {
            "accuracy": accuracy,
            "classification_report": report,
        }

    # 7. Save trained model using joblib
    def save_model(self, model: XGBClassifier, metadata: dict[str, Any]) -> None:
        self.model_output_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "model": model,
                "feature_columns": self.feature_columns,
                "metadata": metadata,
            },
            self.model_output_path,
        )

    def run(self) -> PipelineArtifacts:
        self.load_csv_data()
        self.clean_missing_values()
        self.feature_engineering()

        x_train, x_test, y_train, y_test = self.train_test_split_data()
        model = self.train_model(x_train, y_train)
        evaluation = self.evaluate(model, x_test, y_test)

        metadata = {
            "accuracy": evaluation["accuracy"],
            "train_rows": int(len(x_train)),
            "test_rows": int(len(x_test)),
            "features": self.feature_columns,
        }
        self.save_model(model, metadata)

        return PipelineArtifacts(
            model_path=str(self.model_output_path),
            accuracy=evaluation["accuracy"],
            train_rows=int(len(x_train)),
            test_rows=int(len(x_test)),
            features=self.feature_columns,
        )