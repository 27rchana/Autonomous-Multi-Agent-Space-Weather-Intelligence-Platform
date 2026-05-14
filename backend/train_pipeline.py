from __future__ import annotations

import argparse

from models.training_pipeline import SolarFlareTrainingPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train solar flare XGBoost model from CSV data.")
    parser.add_argument("--csv", required=True, help="Path to input CSV file.")
    parser.add_argument(
        "--output",
        default="models/artifacts/solar_flare_pipeline.joblib",
        help="Path for saved joblib model artifact.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    pipeline = SolarFlareTrainingPipeline(
        csv_path=args.csv,
        model_output_path=args.output,
    )

    artifacts = pipeline.run()

    print("Training completed")
    print(f"Model saved to: {artifacts.model_path}")
    print(f"Accuracy: {artifacts.accuracy:.4f}")
    print(f"Train rows: {artifacts.train_rows}")
    print(f"Test rows: {artifacts.test_rows}")
    print(f"Features: {', '.join(artifacts.features)}")


if __name__ == "__main__":
    main()
