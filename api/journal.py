"""Journal des prédictions pour le monitoring, sans le texte des SMS."""
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from src.text_utils import extraire_caracteristiques

BASE_DIR = Path(__file__).resolve().parent.parent
_verrou = Lock()


def chemin_journal():
    return Path(
        os.getenv("PREDICTIONS_LOG")
        or BASE_DIR / "data" / "monitoring" / "predictions.jsonl"
    )


def enregistrer_prediction(message, prediction, spam_probability):
    ligne = json.dumps({
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **extraire_caracteristiques(message),
        "prediction": prediction,
        "spam_probability": round(spam_probability, 4),
    })
    try:
        chemin = chemin_journal()
        with _verrou:
            chemin.parent.mkdir(parents=True, exist_ok=True)
            with chemin.open("a", encoding="utf-8") as f:
                f.write(ligne + "\n")
    except OSError as erreur:
        # Le monitoring ne doit jamais empêcher l'API de répondre.
        logging.getLogger("uvicorn.error").warning("Journal indisponible : %s", erreur)
