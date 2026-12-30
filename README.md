Nous sommes le groupe 4 : 
  1712 H-F	RANDRIANANTENAINA Safidinjanahary Jean Hermance
	1720 H-F	JAONINA Sissie Thephanie
	1709 H-F	RAZANAMPARANY Junio Stephane
	1721 H-F	RATSIMBAZAFY Hoby Agnès
		
		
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
| `GET /monitoring` | Tableau de bord du monitoring |
| `POST /predict` | Classification d'un SMS (5000 caractères maximum) |

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"message": "WINNER! Claim your free prize now"}'
```

```json
{"message": "WINNER! Claim your free prize now", "prediction": "spam", "spam_probability": 0.99}
```

## Réentraîner les modèles

`requirements.txt` contient l'environnement complet (entraînement, MLflow, DVC) :

```bash
pip install -r requirements.txt
python src/train_model.py
```

Le script utilise les SMS anglais (`messages_clean.csv`) et leur traduction automatique en
français (`messages_fr.csv`, [source](https://huggingface.co/datasets/dbarbedillo/SMS_Spam_Multilingual_Collection_Dataset),
licence GPL). Il **remplace** les modèles du dossier `models/`. L'API utilise `logistic_regression.pkl`.

Résultats sur les SMS de test (1 020 par langue, jamais vus à l'entraînement) :

| Langue | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Anglais | 0,990 | 0,982 | 0,933 | 0,957 |
| Français (traduit) | 0,989 | 0,982 | 0,925 | 0,953 |

Limite : le corpus est ancien et ne contient presque pas de fraudes récentes (faux
conseiller bancaire, « Maman, j'ai changé de numéro »). Le modèle peut les manquer.

Pour consulter les résultats :

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

`src/preprocess.py` et `src/inspect_dataset.py` nécessitent le fichier brut
`data/raw/SMSSpamCollection.tsv`. Il n'est pas versionné dans Git et aucun stockage
distant DVC n'est configuré : il faut l'ajouter manuellement.

## Monitoring avec Evidently

```bash
pip install -r requirements-monitoring.txt
python src/monitoring.py                       # lot historique : pas de dérive attendue
python src/monitoring.py --source derive       # lot modifié : dérive attendue
python src/monitoring.py --source production   # prédictions réelles de l'API
```

`requirements-monitoring.txt` installe pandas 2, car Evidently 0.7.23 ne fonctionne pas avec pandas 3.
Les rapports HTML sont créés dans `reports/`. `./run_monitoring.sh` (Linux) ou
`run_monitoring.ps1` (Windows) lance l'analyse et ouvre le rapport.

À chaque `/predict`, l'API ajoute une ligne à `data/monitoring/predictions.jsonl` : date, longueur,
nombre de mots, chiffres, majuscules, ponctuation, prédiction et probabilité. **Le texte du SMS
n'est jamais enregistré.** La variable `PREDICTIONS_LOG` permet de choisir un autre fichier. Dans un
conteneur, utilisez un volume persistant, sinon le journal est perdu au redémarrage.

La page http://localhost:8000/monitoring affiche les prédictions et les rapports déjà générés. Sur un
site public, définissez la variable `MONITORING_PASSWORD` pour la protéger : le navigateur demandera
alors un mot de passe (le nom d'utilisateur est libre).

Une dérive signale un changement dans les données, pas une erreur du modèle. Sous 500 prédictions,
elle peut être due au hasard.

## Tests

```bash
pip install pytest httpx
python -m pytest
```

## Structure

```
api/        API FastAPI
frontend/   Interface web
src/        Prétraitement, entraînement et monitoring
tests/      Tests de l'API
models/     Modèles entraînés
data/       Données brutes (DVC) et nettoyées
```
