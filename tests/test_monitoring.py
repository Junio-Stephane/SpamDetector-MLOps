import pytest
from fastapi.testclient import TestClient

from api import monitoring
from api.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def environnement(tmp_path, monkeypatch):
    monkeypatch.setenv("PREDICTIONS_LOG", str(tmp_path / "predictions.jsonl"))
    monkeypatch.delenv("MONITORING_PASSWORD", raising=False)
    monkeypatch.setattr(monitoring, "REPORT_DIR", tmp_path)
    return tmp_path


def test_page_et_journal_vide():
    assert client.get("/monitoring").status_code == 200
    stats = client.get("/monitoring/stats").json()
    assert stats["total"] == 0
    assert stats["recent"] == []
    assert stats["reports"] == []


def test_statistiques(environnement):
    client.post("/predict", json={"message": "WINNER! Claim your free prize now, call 09061701461"})
    client.post("/predict", json={"message": "Are we still meeting for lunch today?"})
    with (environnement / "predictions.jsonl").open("a") as f:
        f.write("ligne incomplete\n")
    stats = client.get("/monitoring/stats").json()
    assert (stats["total"], stats["spam"], stats["ham"]) == (2, 1, 1)
    assert stats["recent"][0]["prediction"] == "ham"


def test_rapports(environnement):
    assert client.get("/monitoring/reports/derive").status_code == 404
    (environnement / "monitoring_report_derive.html").write_text("ok")
    assert client.get("/monitoring/reports/derive").text == "ok"
    assert client.get("/monitoring/reports/inconnu").status_code == 404


@pytest.mark.parametrize("chemin", ["", "/stats", "/reports/derive"])
def test_mot_de_passe(chemin, monkeypatch):
    monkeypatch.setenv("MONITORING_PASSWORD", "secret")
    url = f"/monitoring{chemin}"
    assert client.get(url).status_code == 401
    assert client.get(url, auth=("admin", "faux")).status_code == 401
    assert client.get(url, auth=("admin", "secret")).status_code != 401
