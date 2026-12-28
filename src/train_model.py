
import pandas as pd
import joblib
import mlflow

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.metrics import precision_score, recall_score, f1_score

df = pd.read_csv("data/processed/messages_clean.csv")

df = df.dropna(subset=["message_clean"])
df = df[df["message_clean"].str.strip() != ""]

X = df["message_clean"]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

modeles = {
    "Naive Bayes": MultinomialNB(),
    "Logistic Regression": LogisticRegression(max_iter=1000)
}

mlflow.set_experiment("Detection_SMS_Spam")

for nom, modele in modeles.items():

    with mlflow.start_run(run_name=nom):

        pipeline = Pipeline([
            ("vectorizer", CountVectorizer()),
            ("classifier", modele)
        ])

        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, pos_label="spam")
        recall = recall_score(y_test, y_pred, pos_label="spam")
        f1 = f1_score(y_test, y_pred, pos_label="spam")

        print("\nModèle :", nom)
        print("Accuracy :", accuracy)
        print("Precision :", precision)
        print("Recall :", recall)
        print("F1-score :", f1)

        print("\nRapport de classification :")
        print(classification_report(y_test, y_pred))

        print("Matrice de confusion :")
        print(confusion_matrix(y_test, y_pred))


        mlflow.log_param("modele", nom)
        mlflow.log_param("vectorizer", "CountVectorizer")
        mlflow.log_param("test_size", 0.2)

        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("precision", precision)
        mlflow.log_metric("recall", recall)
        mlflow.log_metric("f1_score", f1)

        nom_fichier = nom.lower().replace(" ", "_")
        joblib.dump(pipeline, f"models/{nom_fichier}.pkl")

        mlflow.sklearn.log_model(
            pipeline,
            name=nom_fichier
        )

print("\nEntraînement et suivi MLflow terminés.")
