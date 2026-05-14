from fastapi import APIRouter, File, HTTPException, UploadFile
import tempfile
from pathlib import Path

from ..models.training_pipeline import SolarFlareTrainingPipeline
from ..models.training_schema import TrainingResponse

router = APIRouter(prefix="/train", tags=["training"])


@router.post("/csv", response_model=TrainingResponse)
async def train_from_csv(file: UploadFile = File(...)) -> TrainingResponse:
    """Train XGBoost model from uploaded CSV file."""
    
    if not file.filename or not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV file")
    
    try:
        with tempfile.NamedTemporaryFile(mode='w+b', suffix='.csv', delete=False) as tmp:
            contents = await file.read()
            tmp.write(contents)
            tmp_path = tmp.name
        
        output_path = Path(__file__).parent / "artifacts" / "solar_flare_uploaded_model.joblib"
        
        pipeline = SolarFlareTrainingPipeline(
            csv_path=tmp_path,
            model_output_path=str(output_path),
        )
        
        artifacts = pipeline.run()
        
        Path(tmp_path).unlink()
        
        return TrainingResponse(
            success=True,
            model_path=str(output_path),
            accuracy=artifacts.accuracy,
            train_rows=artifacts.train_rows,
            test_rows=artifacts.test_rows,
            features=artifacts.features,
            message=f"Training completed with {artifacts.accuracy:.4f} accuracy",
        )
    
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(exc)}") from exc
