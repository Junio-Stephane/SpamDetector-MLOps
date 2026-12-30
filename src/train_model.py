"""Entraîne les modèles, les évalue et les enregistre dans models/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, make_union

from src.donnees import BASE_DIR, charger_donnees, separer

try:
    import mlflow
except ImportError:
    mlflow = None
    print("MLflow absent : entraînement sans suivi des expériences.")


def creer_modeles():
    mots = TfidfVectorizer(
        ngram_range=(1, 2), min_df=2, sublinear_tf=True,
        token_pattern=r"(?u)\b\w+\b|[!?]",
    )
    # Les fragments de mots résistent mieux aux fautes et abréviations.
    caracteres = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True
    )
    return {
        "naive_bayes": make_pipeline(CountVectorizer(), MultinomialNB()),
        "logistic_regression": make_pipeline(
            make_union(mots, caracteres),
            LogisticRegression(C=10, class_weight="balanced", max_iter=2000),
        ),
    }


def evaluer(vrai, pred):
    return {
        "accuracy": accuracy_score(vrai, pred),
        "precision": precision_score(vrai, pred, pos_label="spam"),
        "recall": recall_score(vrai, pred, pos_label="spam"),
        "f1": f1_score(vrai, pred, pos_label="spam"),
    }


def main():
    train, test = separer(charger_donnees())
    print(f"Entraînement : {len(train)} SMS, test : {len(test)} SMS")

    if mlflow:
        mlflow.set_tracking_uri(f"sqlite:///{BASE_DIR / 'mlflow.db'}")
        mlflow.set_experiment("Detection_SMS_Spam")

    for nom, modele in creer_modeles().items():
        modele.fit(train["message_clean"], train["label"])
        pred = modele.predict(test["message_clean"])
        metriques = {}
        print(f"\n{nom}")
        for langue in ("en", "fr"):
            masque = (test["langue"] == langue).to_numpy()
            resultats = evaluer(test["label"][masque], pred[masque])
            print(f"  {langue} :", *(f"{c}={v:.3f}" for c, v in resultats.items()))
            print(confusion_matrix(
                test["label"][masque], pred[masque], labels=["ham", "spam"]
            ))
            metriques.update({f"{c}_{langue}": v for c, v in resultats.items()})

        chemin = BASE_DIR / "models" / f"{nom}.pkl"
        joblib.dump(modele, chemin, compress=3)

        if mlflow:
            with mlflow.start_run(run_name=nom):
                mlflow.log_params({"modele": nom, "test_size": 0.2})
                mlflow.log_metrics(metriques)
                mlflow.log_artifact(str(chemin))


if __name__ == "__main__":
    main()
