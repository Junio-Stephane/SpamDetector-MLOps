"""Compare un lot de SMS au jeu de référence avec Evidently.

  python src/monitoring.py                      lot historique (sans dérive attendue)
  python src/monitoring.py --source derive      lot volontairement modifié (dérive attendue)
  python src/monitoring.py --source production  prédictions enregistrées par l'API
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
import pandas as pd
from evidently import DataDefinition, Dataset, Report
from evidently.presets import DataDriftPreset, DataSummaryPreset
from sklearn.metrics import classification_report

from api.journal import chemin_journal
from src.donnees import BASE_DIR, charger_donnees, separer
from src.text_utils import extraire_caracteristiques, nettoyer_texte

MODEL_PATH = BASE_DIR / "models" / "logistic_regression.pkl"
REPORT_DIR = BASE_DIR / "reports"
NUMERIQUES = [
    "message_length", "word_count", "digit_count",
    "uppercase_count", "punctuation_count",
]
MINIMUM_PRODUCTION = 30
LOT_FIABLE = 500


def construire_donnees(df, model):
    donnees = pd.DataFrame([extraire_caracteristiques(m) for m in df["message"]])
    donnees["prediction"] = model.predict(df["message"].map(nettoyer_texte))
    donnees["target"] = df["label"].to_numpy()
    return donnees


def creer_lot_derive(df):
    """Simule un changement : autant de spams que de ham, et des SMS plus longs."""
    n = int((df["label"] == "spam").sum())
    lot = pd.concat([
        df[df["label"] == "spam"],
        df[df["label"] == "ham"].sample(n, random_state=42),
    ]).copy()
    lot["message"] = lot["message"] + " " + lot["message"]
    return lot


def charger_production():
    chemin = chemin_journal()
    if not chemin.exists():
        sys.exit(f"Aucune prédiction enregistrée : {chemin} n'existe pas.")
    df = pd.read_json(chemin, lines=True)
    if len(df) < MINIMUM_PRODUCTION:
        sys.exit(
            f"Seulement {len(df)} prédictions : il en faut au moins "
            f"{MINIMUM_PRODUCTION} pour une comparaison utile."
        )
    if len(df) < LOT_FIABLE:
        print(f"Attention : {len(df)} prédictions seulement. Sous {LOT_FIABLE}, "
              "une dérive signalée peut être due au hasard.")
    return df[NUMERIQUES + ["prediction"]]


def afficher_derive(resultat):
    """Affiche la dérive par colonne et renvoie la liste des colonnes en dérive."""
    en_derive = []
    print("\nDérive par colonne (score / seuil)")
    for metrique in resultat.dict()["metrics"]:
        config = metrique.get("config", {})
        if not config.get("type", "").endswith("ValueDrift"):
            continue
        colonne, methode = config["column"], config["method"]
        score, seuil = float(metrique["value"]), config["threshold"]
        # Pour une p-value, la dérive correspond à une valeur faible.
        derive = score < seuil if "p_value" in methode else score >= seuil
        if derive:
            en_derive.append(colonne)
        print(f"  {'DÉRIVE' if derive else 'stable':7} {colonne:18} "
              f"{score:.3f} / {seuil}  ({methode})")
    return en_derive


def analyser(source):
    model = joblib.load(MODEL_PATH)
    reference_df, test_df = separer(charger_donnees())
    reference = construire_donnees(reference_df, model)

    if source == "production":
        courant = charger_production()
        reference = reference[courant.columns]
    else:
        lot = creer_lot_derive(test_df) if source == "derive" else test_df
        courant = construire_donnees(lot, model)

    categories = [c for c in ("prediction", "target") if c in courant]
    definition = DataDefinition(
        numerical_columns=NUMERIQUES, categorical_columns=categories
    )
    resultat = Report([DataDriftPreset(), DataSummaryPreset()]).run(
        Dataset.from_pandas(courant, data_definition=definition),
        Dataset.from_pandas(reference, data_definition=definition),
    )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    chemin = REPORT_DIR / (
        "monitoring_report.html" if source == "historique"
        else f"monitoring_report_{source}.html"
    )
    resultat.save_html(str(chemin))

    print(f"Référence : {len(reference)} SMS, lot courant : {len(courant)} SMS")
    en_derive = afficher_derive(resultat)
    part = (courant["prediction"] == "spam").mean()
    part_ref = (reference["prediction"] == "spam").mean()
    print(f"\nPart de spams prédits : {part:.1%} (référence : {part_ref:.1%})")
    if "target" in courant:
        print("\nPerformance réelle (étiquettes connues)")
        print(classification_report(courant["target"], courant["prediction"], digits=3))
    else:
        print("Performance réelle non mesurable : les vraies étiquettes sont inconnues.")
    print(f"Rapport créé : {chemin}")
    return en_derive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monitoring Evidently")
    parser.add_argument(
        "--source", choices=["historique", "derive", "production"],
        default="historique",
    )
    analyser(parser.parse_args().source)
