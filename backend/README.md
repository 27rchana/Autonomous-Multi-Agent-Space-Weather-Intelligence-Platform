# Backend Solar Flare Prediction

This backend now includes an XGBoost model that predicts the probability of a dangerous solar flare using:

- X-ray flux
- Sunspot count
- Flare intensity

## Install

```powershell
pip install -r requirements.txt
```

## Run API

```powershell
python -m uvicorn backend.main:app --reload
```

## Prediction Endpoints

- `GET /prediction/status` : Model metadata and training status.
- `POST /prediction/train` : Train the XGBoost model using historical flare data.
- `POST /prediction/dangerous-flare` : Predict dangerous flare probability.

### Sample Prediction Request

```json
{
  "xray_flux": 0.00012,
  "sunspot_count": 155,
  "flare_intensity": 6.4
}
```

### Sample Response

```json
{
  "probability": 0.82,
  "risk_category": "CRITICAL"
}
```

## CSV Training Pipeline (7 Steps)

This pipeline provides the following workflow:

1. Load CSV data
2. Clean missing values
3. Feature engineering
4. Train/test split
5. Train XGBoost model
6. Evaluate accuracy
7. Save trained model using `joblib`

### Run pipeline

```powershell
cd backend
python train_pipeline.py --csv data/sample_solar_flare_training.csv --output models/artifacts/solar_flare_pipeline.joblib
```

Expected output includes accuracy, train/test sizes, and saved model path.
