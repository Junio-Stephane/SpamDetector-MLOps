from fastapi import FastAPI, HTTPException
from pathlib import Path
import joblib
import re
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import SMSRequest, PredictionResponse

app = FastAPI(
    title="SpamDetector API",
    description="API de détection des SMS indésirables avec Machine Learning",
    version="1.0.0"
)



BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "naive_bayes.pkl"
FRONTEND_DIR = BASE_DIR / "frontend"

model = joblib.load(MODEL_PATH)

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR / "static"),
    name="static"
)

def nettoyer_texte(texte):
    texte = texte.lower()
    texte = re.sub(r"[^a-z\s]", " ", texte)
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()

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
        "model": "Naive Bayes"
    }

@app.post("/predict", response_model=PredictionResponse)
def predict_sms(data: SMSRequest):

    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=422,
            detail="The message does not contain any usable text."
        )

    message_clean = nettoyer_texte(message)

    if not message_clean:
        raise HTTPException(
            status_code=422,
            detail="The message does not contain any usable text.."
        )

    prediction = model.predict([message_clean])[0]

    return {
        "message": message,
        "prediction": prediction
    }