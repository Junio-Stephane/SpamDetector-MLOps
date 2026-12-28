from pathlib import Path
import joblib
from fastapi import FastAPI

from api.schemas import SMSRequest, PredictionResponse
from src.preprocess import nettoyer_texte

# Chemins dynamiques (indépendants du dossier de lancement)
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "naive_bayes.pkl"

# Chargement du modèle déjà entraîné (NE PAS réentraîner)
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Modèle introuvable : {MODEL_PATH}")

model = joblib.load(MODEL_PATH)

# Application FastAPI
app = FastAPI(
    title="Spam Detector API",
    description="API de détection de SMS spam (HAM / SPAM)",
    version="1.0.0",
)


@app.get("/")
def root():
    """Présentation de l'API."""
    return {
        "api": "Spam Detector API",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "Présentation",
            "GET /health": "Vérification de l'état",
            "POST /predict": "Classification d'un SMS",
        },
        "docs": "/docs",
    }


@app.get("/health")
def health():
    """Vérification de l'état de l'API."""
    return {"status": "healthy", "model_loaded": True}


@app.post("/predict", response_model=PredictionResponse)
def predict(request: SMSRequest):
    """Classifie un SMS en spam ou ham."""
    cleaned = nettoyer_texte(request.message)
    prediction = model.predict([cleaned])[0]

    label = "spam" if str(prediction) in ("1", "spam", "SPAM") else "ham"

    return PredictionResponse(
        message=request.message,
        prediction=label,
    )