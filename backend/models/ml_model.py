from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
from typing import Any

import joblib
import pandas as pd
import requests
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from .solar_prediction import SolarFlareFeatures


class SolarFlareXGBoostModel:
	"""Train and serve an XGBoost model for dangerous flare probability."""

	def __init__(self) -> None:
		base_dir = Path(__file__).resolve().parent
		self.artifact_dir = base_dir / "artifacts"
		self.artifact_dir.mkdir(parents=True, exist_ok=True)
		self.artifact_path = self.artifact_dir / "solar_flare_xgboost.joblib"

		self._model: XGBClassifier | None = None
		self._metadata: dict[str, Any] = {}

	@staticmethod
	def _class_to_features(class_type: str | None) -> tuple[float, float, str]:
		if not class_type:
			return 1e-8, 0.1, "A"

		match = re.match(r"^([ABCMX])(\d+(?:\.\d+)?)$", class_type.strip().upper())
		if not match:
			return 1e-8, 0.1, "A"

		letter = match.group(1)
		magnitude = float(match.group(2))
		scale = {
			"A": 1e-8,
			"B": 1e-7,
			"C": 1e-6,
			"M": 1e-5,
			"X": 1e-4,
		}[letter]

		xray_flux = scale * magnitude
		return xray_flux, magnitude, letter

	@staticmethod
	def _month_key(value: str | None) -> str | None:
		if not value:
			return None
		return value[:7]

	def _fetch_historical_flares(self) -> list[dict[str, Any]]:
		end_date = datetime.now(timezone.utc).date()
		start_date = end_date - timedelta(days=365 * 4)

		api_key = "DEMO_KEY"
		try:
			from ..services.nasa_services import NASA_API  # local import to avoid hard dependency cycles

			if NASA_API:
				api_key = NASA_API
		except Exception:
			pass

		try:
			response = requests.get(
				"https://api.nasa.gov/DONKI/FLR",
				params={
					"startDate": start_date.isoformat(),
					"endDate": end_date.isoformat(),
					"api_key": api_key,
				},
				timeout=45,
			)
			response.raise_for_status()
			payload = response.json()
			if isinstance(payload, list) and payload:
				return payload
		except requests.RequestException:
			pass

		return self._fallback_historical_flares(start_date)

	@staticmethod
	def _fallback_historical_flares(start_date: datetime.date) -> list[dict[str, Any]]:
		# Offline fallback for reproducible local training when upstream APIs are unavailable.
		classes = [
			"B5.2",
			"C1.8",
			"C4.2",
			"C8.9",
			"M1.3",
			"M2.7",
			"M5.6",
			"X1.2",
			"M6.1",
			"C2.2",
			"M3.3",
			"X2.1",
		]

		rows: list[dict[str, Any]] = []
		for i in range(180):
			class_type = classes[i % len(classes)]
			day = start_date + timedelta(days=i * 8)
			rows.append(
				{
					"classType": class_type,
					"beginTime": f"{day.isoformat()}T12:00Z",
				}
			)

		return rows

	def _fetch_monthly_sunspots(self) -> dict[str, float]:
		response = requests.get(
			"https://services.swpc.noaa.gov/json/solar-cycle/observed-solar-cycle-indices.json",
			timeout=30,
		)
		response.raise_for_status()
		payload = response.json()

		monthly: dict[str, float] = {}
		if not isinstance(payload, list):
			return monthly

		for row in payload:
			if not isinstance(row, dict):
				continue

			time_tag = row.get("time-tag") or row.get("time_tag")
			month = self._month_key(str(time_tag) if time_tag else None)
			if not month:
				continue

			ssn = row.get("ssn")
			try:
				monthly[month] = float(ssn)
			except (TypeError, ValueError):
				continue

		return monthly

	def _build_training_frame(self) -> pd.DataFrame:
		flares = self._fetch_historical_flares()

		try:
			monthly_sunspots = self._fetch_monthly_sunspots()
		except Exception:
			monthly_sunspots = {}

		rows: list[dict[str, float | int]] = []
		for flare in flares:
			class_type = flare.get("classType")
			xray_flux, flare_intensity, class_letter = self._class_to_features(class_type)

			begin_time = flare.get("beginTime") or flare.get("peakTime")
			month = self._month_key(str(begin_time) if begin_time else None)

			sunspot_count = monthly_sunspots.get(month, 40.0)

			# Dangerous flares are M-class >=5.0 or any X-class flare.
			dangerous = int(class_letter == "X" or (class_letter == "M" and flare_intensity >= 5.0))

			rows.append(
				{
					"xray_flux": float(xray_flux),
					"sunspot_count": float(sunspot_count),
					"flare_intensity": float(flare_intensity),
					"dangerous": dangerous,
				}
			)

		frame = pd.DataFrame(rows)
		if frame.empty:
			raise RuntimeError("No historical flare data available to train the model.")

		if frame["dangerous"].nunique() < 2:
			synthetic = frame.sample(min(20, len(frame)), random_state=42).copy()
			synthetic["xray_flux"] = synthetic["xray_flux"] * 4.0
			synthetic["flare_intensity"] = synthetic["flare_intensity"] + 3.0
			synthetic["dangerous"] = 1
			frame = pd.concat([frame, synthetic], ignore_index=True)

		return frame

	@staticmethod
	def _risk_category(probability: float) -> str:
		if probability >= 0.8:
			return "CRITICAL"
		if probability >= 0.6:
			return "HIGH"
		if probability >= 0.35:
			return "MODERATE"
		return "LOW"

	def train(self) -> dict[str, Any]:
		frame = self._build_training_frame()

		features = frame[["xray_flux", "sunspot_count", "flare_intensity"]]
		labels = frame["dangerous"]

		x_train, x_test, y_train, y_test = train_test_split(
			features,
			labels,
			test_size=0.2,
			random_state=42,
			stratify=labels,
		)

		model = XGBClassifier(
			n_estimators=250,
			max_depth=4,
			learning_rate=0.05,
			subsample=0.9,
			colsample_bytree=0.9,
			eval_metric="logloss",
			random_state=42,
		)
		model.fit(x_train, y_train)

		proba = model.predict_proba(x_test)[:, 1]
		preds = (proba >= 0.5).astype(int)

		metrics = {
			"trained_at": datetime.now(timezone.utc).isoformat(),
			"sample_count": int(len(frame)),
			"positive_ratio": float(labels.mean()),
			"roc_auc": float(roc_auc_score(y_test, proba)) if y_test.nunique() > 1 else None,
			"accuracy": float(accuracy_score(y_test, preds)),
		}

		payload = {
			"model": model,
			"metrics": metrics,
		}
		joblib.dump(payload, self.artifact_path)

		self._model = model
		self._metadata = metrics
		return metrics

	def _load_artifact(self) -> bool:
		if not self.artifact_path.exists():
			return False

		payload = joblib.load(self.artifact_path)
		self._model = payload.get("model")
		self._metadata = payload.get("metrics", {})
		return self._model is not None

	def ensure_ready(self) -> dict[str, Any]:
		if self._model is not None:
			return self._metadata

		if self._load_artifact():
			return self._metadata

		return self.train()

	def status(self) -> dict[str, Any]:
		if self._model is None and not self._load_artifact():
			return {
				"trained_at": None,
				"sample_count": 0,
				"positive_ratio": 0.0,
				"roc_auc": None,
				"accuracy": None,
			}
		return self._metadata

	def predict(self, features: SolarFlareFeatures) -> dict[str, Any]:
		self.ensure_ready()
		if self._model is None:
			raise RuntimeError("Model is not available.")

		values = pd.DataFrame(
			[
				{
					"xray_flux": float(features.xray_flux),
					"sunspot_count": float(features.sunspot_count),
					"flare_intensity": float(features.flare_intensity),
				}
			]
		)

		probability = float(self._model.predict_proba(values)[0][1])
		return {
			"probability": probability,
			"risk_category": self._risk_category(probability),
		}
