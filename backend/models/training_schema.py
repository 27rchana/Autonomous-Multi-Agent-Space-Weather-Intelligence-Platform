from pydantic import BaseModel, Field


class TrainingResponse(BaseModel):
    success: bool
    model_path: str
    accuracy: float = Field(..., ge=0, le=1)
    train_rows: int
    test_rows: int
    features: list[str]
    message: str = ""
