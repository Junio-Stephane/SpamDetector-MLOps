import json
import os
import secrets
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from api.journal import chemin_journal

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
RAPPORTS = {
    "production": "monitoring_report_production.html",
    "historique": "monitoring_report.html",
    "derive": "monitoring_report_derive.html",
}
MINIMUM_PRODUCTION = 30

securite = HTTPBasic(auto_error=False)


def verifier_acces(identifiants: HTTPBasicCredentials | None = Depends(securite)):
    attendu = os.getenv("MONITORING_PASSWORD")
    if not attendu:
        return
    if identifiants is None or not secrets.compare_digest(
        identifiants.password.encode(), attendu.encode()
    ):
        raise HTTPException(
            status_code=401,
            detail="Password required.",
            headers={"WWW-Authenticate": "Basic"},
        )


router = APIRouter(prefix="/monitoring", dependencies=[Depends(verifier_acces)])


def lire_journal():
    chemin = chemin_journal()
    if not chemin.is_file():
        return []
    lignes = []
    with chemin.open(encoding="utf-8") as f:
        for ligne in f:
            try:
                lignes.append(json.loads(ligne))
            except json.JSONDecodeError:
                continue
    return lignes


def lister_rapports():
    rapports = []
    for nom, fichier in RAPPORTS.items():
        chemin = REPORT_DIR / fichier
        if chemin.is_file():
            date = datetime.fromtimestamp(chemin.stat().st_mtime, timezone.utc)
            rapports.append({"name": nom, "date": date.isoformat(timespec="seconds")})
    return rapports


@router.get("", include_in_schema=False)
def page():
    return FileResponse(BASE_DIR / "frontend" / "monitoring.html")


@router.get("/stats")
def statistiques():
    lignes = lire_journal()
    total = len(lignes)
    spam = Counter(ligne["prediction"] for ligne in lignes)["spam"]
    return {
        "total": total,
        "spam": spam,
        "ham": total - spam,
        "spam_rate": spam / total if total else 0,
        "minimum": MINIMUM_PRODUCTION,
        "recent": lignes[-10:][::-1],
        "reports": lister_rapports(),
    }


@router.get("/reports/{nom}")
def rapport(nom: str):
    fichier = RAPPORTS.get(nom)
    if fichier is None or not (REPORT_DIR / fichier).is_file():
        raise HTTPException(status_code=404, detail="Report not found.")
    return FileResponse(REPORT_DIR / fichier)
