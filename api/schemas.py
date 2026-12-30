from pydantic import BaseModel, Field

class SMSRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Message SMS à analyser"
    )

# Résultat retourné par l'API
class PredictionResponse(BaseModel):
    message: str
    prediction: str
    spam_probability: float
