"""Chargement et séparation du dataset, identiques pour l'entraînement et le monitoring."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from src.text_utils import contient_du_texte, nettoyer_texte

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "messages_clean.csv"
# Traduction automatique du même corpus (licence GPL) :
# https://huggingface.co/datasets/dbarbedillo/SMS_Spam_Multilingual_Collection_Dataset
FR_PATH = BASE_DIR / "data" / "processed" / "messages_fr.csv"


def charger_donnees():
    df = pd.read_csv(DATA_PATH, usecols=["label", "message"], keep_default_na=False)
    df = df[df["message"].map(contient_du_texte)].copy()
    # Le nettoyage est recalculé ici pour être toujours le même que dans l'API.
    df["message_clean"] = df["message"].map(nettoyer_texte)
    # Sans doublons, un même SMS ne peut pas être à la fois appris et testé.
    return df.drop_duplicates("message_clean").reset_index(drop=True)


def ajouter_francais(df):
    """Ajoute la traduction française des SMS de df, et d'eux seuls."""
    fr = pd.read_csv(FR_PATH, keep_default_na=False)
    fr["cle"] = fr["message"].map(nettoyer_texte)
    fr = fr[fr["cle"].isin(df["message_clean"])].drop_duplicates("cle")
    fr = fr[fr["message_fr"].map(contient_du_texte)]
    fr = pd.DataFrame({"label": fr["label"], "message": fr["message_fr"]})
    fr["message_clean"] = fr["message"].map(nettoyer_texte)
    return pd.concat([df.assign(langue="en"), fr.assign(langue="fr")]).reset_index(
        drop=True
    )


def separer(df):
    """Sépare avant d'ajouter le français : un SMS et sa traduction restent ensemble."""
    train, test = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df["label"]
    )
    return ajouter_francais(train), ajouter_francais(test)
