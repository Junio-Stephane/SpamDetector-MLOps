from fastapi import FastAPI, HTTPException
from pathlib import Path
import joblib
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import SMSRequest, PredictionResponse
from api.journal import enregistrer_prediction
from api.monitoring import router as monitoring_router
from src.text_utils import contient_du_texte, nettoyer_texte

app = FastAPI(
    title="SpamDetector API",
    description="API de détection des SMS indésirables avec Machine Learning",
    version="1.0.0"
)



BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "logistic_regression.pkl"
FRONTEND_DIR = BASE_DIR / "frontend"

model = joblib.load(MODEL_PATH)

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR / "static"),
    name="static"
)

app.include_router(monitoring_router)

# @app.get("/")
# def accueil():
#     return {
#         "message": "Bienvenue sur SpamDetector API",
#         "documentation": "/docs"
#     }
@app.get("/")
def accueil():
    return FileResponse(FRONTEND_DIR / "index.html")

@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": "Logistic Regression"
    }

@app.post("/predict", response_model=PredictionResponse)
def predict_sms(data: SMSRequest):

    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=422,
            detail="The message does not contain any usable text."
        )

    if not contient_du_texte(message):
        raise HTTPException(
            status_code=422,
            detail="The message does not contain any usable text."
        )

    probabilites = model.predict_proba([nettoyer_texte(message)])[0]
    spam_probability = float(probabilites[list(model.classes_).index("spam")])
    prediction = "spam" if spam_probability >= 0.5 else "ham"

    enregistrer_prediction(message, prediction, spam_probability)

    return {
        "message": message,
        "prediction": prediction,
        "spam_probability": spam_probability
    }
