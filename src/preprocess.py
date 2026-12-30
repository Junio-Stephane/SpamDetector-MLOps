
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from src.text_utils import nettoyer_texte

df = pd.read_csv(
    "data/raw/SMSSpamCollection.tsv",
    sep="\t",
    header=None,
    names=["label", "message"]
)

df["message_clean"] = df["message"].apply(nettoyer_texte)

df.to_csv("data/processed/messages_clean.csv", index=False)

print("Prétraitement terminé.")
print(df[["label", "message", "message_clean"]].head())
