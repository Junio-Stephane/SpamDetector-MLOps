from pydantic import BaseModel, Field


class SMSRequest(BaseModel):
    """Schéma de la requête POST /predict."""
    message: str = Field(
        ...,
        min_length=1,
        description="Le SMS à classifier (ne doit pas être vide)"
    )


class PredictionResponse(BaseModel):
    """Schéma de la réponse de POST /predict."""
    message: str
    prediction: str