
import pandas as pd
import re

df = pd.read_csv(
    "data/raw/SMSSpamCollection.tsv",
    sep="\t",
    header=None,
    names=["label", "message"]
)

def nettoyer_texte(texte):
    texte = texte.lower()
    texte = re.sub(r"[^a-z\s]", " ", texte)
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()

df["message_clean"] = df["message"].apply(nettoyer_texte)

df.to_csv("data/processed/messages_clean.csv", index=False)

print("Prétraitement terminé.")
print(df[["label", "message", "message_clean"]].head())
