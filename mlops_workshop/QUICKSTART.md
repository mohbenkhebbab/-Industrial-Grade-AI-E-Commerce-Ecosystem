# mlops_workshop/QUICKSTART.md
# 🚀 Quick Start - MLOps Integration

## Prérequis

```bash
# Python 3.9+
python --version

# Vérifier que vous êtes à la racine du projet ESPRIT_PI
# Structure:
# Esprit_PI_ERPBI_6_2025_2026_E_Commerce/
# ├── 02_ML_Engineering/    (données & modèles existants)
# ├── mlops_workshop/        (ce dossier)
# └── E_Commerce__airflow_Orchestration/
```

---

## 1️⃣ Installation Locale

```bash
# Naviguer au dossier MLOps
cd mlops_workshop

# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Installer les dépendances
pip install -r requirements-docker.txt

# Vérifier la configuration
python config.py
```

---

## 2️⃣ Vérifier les Données

```bash
# Lister les données disponibles
python src/data_loader.py

# Sortie attendue:
# ✅ Fichiers disponibles
# RAW:
#   - fact_activite.csv
# PROCESSED:
#   - dataset_ml.csv
#   - dataset_ml_features.csv
```

---

## 3️⃣ Lancer Localement

### Option A: API Seulement

```bash
# Terminal 1 - API
uvicorn api:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Tester
curl http://localhost:8000/health
curl http://localhost:8000/models
curl http://localhost:8000/data-info
```

### Option B: Entraîner les Modèles

```bash
# Entraîner la pipeline
python main.py

# Logs:
# 2026-04-26 10:30:45 - INFO - 🎯 MLOPS PIPELINE - ESPRIT_PI E-COMMERCE
# 2026-04-26 10:30:45 - INFO - 📊 Chargement des données...
# 2026-04-26 10:31:20 - INFO - 🔧 Prétraitement...
# 2026-04-26 10:32:45 - INFO - 🚀 Entraînement des modèles...
# 2026-04-26 10:35:10 - INFO - ✅ PIPELINE COMPLÉTÉE AVEC SUCCÈS!
```

---

## 4️⃣ Déployer avec Docker

```bash
# Construire l'image
docker-compose build

# Lancer tous les services
docker-compose up -d

# Services:
# 🌐 API:        http://localhost:8000
# 📊 MLFlow:     http://localhost:5000
# 📈 Prometheus: http://localhost:9090
# 📉 Grafana:    http://localhost:3000 (admin/esprit123)

# Voir les logs
docker-compose logs -f api
docker-compose logs -f trainer

# Arrêter
docker-compose down
```

---

## 5️⃣ Intégration Airflow

```bash
# Naviguer à Airflow
cd ../E_Commerce__airflow_Orchestration

# Créer la connexion MLOps dans Airflow
# (Admin → Connections)
# Connection ID: mlops_local
# Connection Type: HTTP
# Host: http://localhost:8000

# Activer le DAG dans Airflow UI
# airflow.apache.org:8080 → DAGs → esprit_pi_mlops_pipeline → Toggle ON

# Ou via CLI:
airflow dags unpause esprit_pi_mlops_pipeline
```

---

## 🎯 Commandes Utiles

```bash
# Development
make check-config      # Voir la configuration
make check-data        # Voir les données
make lint              # Vérifier le code
make format            # Formatter le code
make test              # Tests unitaires

# Production
make docker-up         # Démarrer services
make docker-down       # Arrêter services
make logs              # Voir logs Docker

# Help
make help              # Toutes les commandes
```

---

## 📝 Checklist

- [ ] Python 3.9+ installé
- [ ] Virtual env créé et activé
- [ ] Dépendances installées
- [ ] Données vérifiées (2-3 fichiers CSV)
- [ ] Config valide (`python config.py`)
- [ ] API lance (`uvicorn api:app --reload`)
- [ ] Tests passent (`make test`)
- [ ] Docker fonctionne (`docker-compose up`)
- [ ] Grafana accessible (localhost:3000)
- [ ] DAG visible dans Airflow

---

## 🐛 Troubleshooting

### Import Error: No module named 'config'

```bash
# Vérifier que vous êtes dans le dossier mlops_workshop
pwd  # doit finir par mlops_workshop

# Réinstaller
pip install -e .
```

### Connection refused: 127.0.0.1:5000

```bash
# MLFlow pas démarré
# Lancer le container
docker-compose up -d mlflow

# Ou lancer manuellement
mlflow server --host 0.0.0.0 --backend-store-uri file:./mlflow
```

### No such file: 02_ML_Engineering/data/processed/dataset_ml_features.csv

```bash
# Les données n'existent pas
# Vérifier la structure du projet:
ls ../../02_ML_Engineering/data/processed/

# Créer des données d'exemple si nécessaire
python -c "import pandas as pd; pd.DataFrame({'a': [1,2,3]}).to_csv('../../02_ML_Engineering/data/processed/dataset_ml_features.csv')"
```

---

## 📞 Support

- Configuration: Voir `config.py`
- Logs: `mlops_workshop/logs/`
- API Docs: http://localhost:8000/docs
- MLFlow UI: http://localhost:5000

---

## 🎓 Prochaines Étapes

1. **Notebooks**: Voir `notebooks/` pour exemples
2. **Tests**: Ajouter tests dans `tests/`
3. **Monitoring**: Configurer dashboards Grafana
4. **Prod**: Déployer sur cluster Kubernetes
5. **CI/CD**: Intégrer avec GitHub Actions
