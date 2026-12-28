
import pandas as pd

df = pd.read_csv(
    "data/raw/SMSSpamCollection.tsv",
    sep="\t",
    header=None,
    names=["label", "message"]
)

print(df.head(10))

print("\nTaille du dataset :")
print(df.shape)

print("\nRépartition des messages :")
print(df["label"].value_counts())

print("\nDonnées manquantes :")
print(df.isnull().sum())

print("\nInformations :")
df.info()
