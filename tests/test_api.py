import json

import pytest
from fastapi.testclient import TestClient

from api.main import app
from src.text_utils import nettoyer_texte

client = TestClient(app)


@pytest.fixture(autouse=True)
def journal(tmp_path, monkeypatch):
    chemin = tmp_path / "predictions.jsonl"
    monkeypatch.setenv("PREDICTIONS_LOG", str(chemin))
    return chemin


def predire(message):
    return client.post("/predict", json={"message": message})


@pytest.mark.parametrize("message, attendu", [
    ("WINNER! Claim your free prize now, call 09061701461", "spam"),
    ("Hi, are we still meeting for lunch today?", "ham"),
])
def test_prediction(message, attendu):
    reponse = predire(message)
    assert reponse.status_code == 200
    assert reponse.json()["prediction"] == attendu
    assert 0 <= reponse.json()["spam_probability"] <= 1


@pytest.mark.parametrize("message", ["", "   ", "?!..."])
def test_message_sans_texte(message, journal):
    assert predire(message).status_code == 422
    assert not journal.exists()


def test_journal_sans_texte_du_sms(journal):
    predire("Rendezvous secret 12")
    contenu = journal.read_text()
    assert "secret" not in contenu
    assert json.loads(contenu)["digit_count"] == 2


def test_journal_indisponible_ne_bloque_pas(tmp_path, monkeypatch):
    monkeypatch.setenv("PREDICTIONS_LOG", str(tmp_path))
    assert predire("Hello there").status_code == 200


def test_nettoyage():
    assert nettoyer_texte("Pay £2.99 at http://x.com or 09061701461 !") == (
        "pay tokargent at tokurl or toktel !"
    )


def test_pages():
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["status"] == "ok"
