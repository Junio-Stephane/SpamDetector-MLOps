# SpamDetector - MLOps

Projet de création d'un modèle IA de détection de spam dans les SMS.
Une API FastAPI classe chaque message en `spam` ou `ham` (message normal) et sert une interface web.

## Lancer l'application

Depuis la racine du projet :

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements-docker.txt
python -m uvicorn api.main:app --reload
```

- Interface web : http://localhost:8000
- Documentation de l'API : http://localhost:8000/docs

### Avec Docker

```bash
docker build -t spamdetector .
docker run --rm -p 7860:7860 spamdetector
```

L'application est alors disponible sur http://localhost:7860.

## Utiliser l'API

| Route | Description |
|---|---|
| `GET /` | Interface web |
| `GET /health` | État du service |
| `POST /predict` | Classification d'un SMS (5000 caractères maximum) |

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"message": "WINNER! Claim your free prize now"}'
```

```json
{"message": "WINNER! Claim your free prize now", "prediction": "spam"}
```

## Réentraîner les modèles

`requirements.txt` contient l'environnement complet (entraînement, MLflow, DVC) :

```bash
pip install -r requirements.txt
python src/train_model.py
```

Le script utilise `data/processed/messages_clean.csv`, enregistre les métriques dans MLflow
et **remplace** les modèles du dossier `models/`. L'API utilise `naive_bayes.pkl`.

Pour consulter les résultats :

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

`src/preprocess.py` et `src/inspect_dataset.py` nécessitent le fichier brut
`data/raw/SMSSpamCollection.tsv`. Il n'est pas versionné dans Git et aucun stockage
distant DVC n'est configuré : il faut l'ajouter manuellement.

## Structure

```
api/        API FastAPI
frontend/   Interface web
src/        Inspection, prétraitement et entraînement
models/     Modèles entraînés
data/       Données brutes (DVC) et nettoyées
```
