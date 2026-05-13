# mlops_workshop/STRUCTURE_FINALE.md
# 📁 Structure Finale Après Intégration MLOps

## Arborescence Complète du Projet

```
Esprit_PI_ERPBI_6_2025_2026_E_Commerce/
│
├── 📄 MLOPS_INTEGRATION_GUIDE.md           ← Guide d'intégration complet
│
├── 📁 01_Data_Extraction_ETL/              [Vide - À compléter]
│
├── 📁 02_ML_Engineering/                   [EXISTANT] ← Données & modèles
│   ├── 📁 data/
│   │   ├── 📁 raw/
│   │   │   └── 📄 fact_activite.csv
│   │   └── 📁 processed/
│   │       ├── 📄 dataset_ml.csv
│   │       └── 📄 dataset_ml_features.csv
│   ├── 📁 models/                         ← Modèles chargés par MLOps
│   │   ├── 📄 classification_model.joblib
│   │   ├── 📄 classification_segment_model.joblib
│   │   ├── 📄 clustering_model.joblib
│   │   ├── 📄 clustering_scaler.joblib
│   │   ├── 📄 regression_revenue_model.joblib
│   │   ├── 📄 user_item_matrix.joblib
│   │   └── 📄 user_similarity_df.joblib
│   └── 📁 reports/
│       ├── 📄 analyse_temporelle.png
│       ├── 📄 correlation_matrix.png
│       ├── 📄 distribution_ca.png
│       └── [8+ graphics files]
│
├── 📁 03_BI_Analytics/                     [Vide - À compléter]
│
├── 📁 04_Documentation/
│   ├── 📄 Analyse du Cahier des Charges (1).odt
│   └── 📄 Objectif Global.docx
│
├── 📁 models/                              [Doublons/Cache]
│   ├── 📄 classification_segment_model.joblib
│   ├── 📄 regression_revenue_model.joblib
│   ├── 📄 user_item_matrix.joblib
│   └── 📄 user_similarity_df.joblib
│
├── 📁 notebooks/                           [EXISTANT]
│   ├── 📄 01_Fondations_Python_ML.ipynb
│   ├── 📄 02_EDA_Exploration.ipynb
│   ├── 📄 03_Feature_Engineering.ipynb
│   ├── 📄 04_Regression.ipynb
│   ├── 📄 04_Regression.py
│   ├── 📄 05_Classification.ipynb
│   ├── 📄 06_Clustering.ipynb
│   ├── 📄 06_Clustering.py
│   ├── 📄 07_TimeSeries.ipynb
│   ├── 📄 07_TimeSeries.py
│   ├── 📄 08_RecommendationSystem.ipynb
│   └── 📁 .ipynb_checkpoints/
│
├── 📁 test_access/
│
├── 📁 E_Commerce__airflow_Orchestration/   [EXISTANT]
│   ├── 📄 docker-compose.yaml
│   ├── 📄 Dockerfile
│   ├── 📄 DBCheck.java
│   ├── 📁 dags/
│   │   ├── 📄 run_master_SA_talend.py     [Existant]
│   │   ├── 📄 talend_etl_granular.py      [Existant]
│   │   ├── 📄 talend_etl_pipeline.py      [Existant]
│   │   ├── 📄 test_airflow.py             [Existant]
│   │   └── 📄 mlops_dag.py                [🆕 NOUVEAU]
│   ├── 📁 logs/                            [Logs Airflow]
│   ├── 📁 scripts/
│   │   ├── 📄 add_ssms_connection.sh
│   │   ├── 📄 ml_api.py
│   │   ├── 📄 setup_airflow.sh
│   │   ├── 📄 start_airflow.sh
│   │   └── 📄 stop_airflow.sh
│   ├── 📁 talend_jobs/                    [45+ Jobs]
│   └── 📁 n8n_Workflows/
│
├── 📁 mlops_workshop/                      [🆕 NOUVEAU - MLOps Infrastructure]
│   ├── 📄 config.py                       [🆕 Configuration centralisée]
│   ├── 📄 main.py                         [ML training pipeline]
│   ├── 📄 api.py                          [FastAPI REST service]
│   ├── 📄 Dockerfile                      [Multi-stage Docker]
│   ├── 📄 docker-compose.yml              [5 services orchestration]
│   │
│   ├── 📄 MLOPS_INTEGRATION_GUIDE.md      [🆕 Cet article]
│   ├── 📄 QUICKSTART.md                   [🆕 Guide rapide]
│   ├── 📄 ARCHITECTURE.md                 [🆕 Architecture détaillée]
│   ├── 📄 STRUCTURE_FINALE.md             [🆕 Vous lisez ceci]
│   │
│   ├── 📄 requirements.txt                [Dependencies]
│   ├── 📄 requirements-docker.txt         [Docker dependencies]
│   ├── 📄 setup.cfg                       [pytest, flake8, black config]
│   ├── 📄 Makefile                        [Dev commands]
│   ├── 📄 flake8                          [Code quality config]
│   │
│   ├── 📁 src/                            [🆕 Source code]
│   │   ├── 📄 __init__.py
│   │   ├── 📄 data_loader.py              [Load data from 02_ML_Engineering]
│   │   ├── 📄 preprocessing.py            [Data preprocessing]
│   │   ├── 📄 model_training.py           [Model training]
│   │   ├── 📄 model_inference.py          [Model inference]
│   │   └── 📄 metrics.py                  [Metrics calculation]
│   │
│   ├── 📁 monitoring/                     [🆕 Prometheus + Grafana config]
│   │   ├── 📄 prometheus.yml
│   │   ├── 📄 grafana-datasource.yml
│   │   ├── 📄 grafana-dashboard-provider.yml
│   │   └── 📄 iris-dashboard.json
│   │
│   ├── 📁 notebooks/                      [📓 Example notebooks]
│   │   ├── 📄 09_Integration_Dataset_Models.ipynb
│   │   ├── 📄 10_MLOps_Pipeline_Demo.ipynb
│   │   └── [À compléter]
│   │
│   ├── 📁 tests/                          [🧪 Unit & integration tests]
│   │   ├── 📄 test_api.py
│   │   ├── 📄 test_pipeline.py
│   │   ├── 📄 test_data_loader.py         [🆕]
│   │   └── 📁 __pycache__/
│   │
│   ├── 📁 logs/                           [📜 Execution logs]
│   │   └── pipeline_*.log
│   │
│   ├── 📁 models/                         [💾 Local model cache]
│   │   └── [Modèles entraînés localement]
│   │
│   └── 📁 venv/                           [Python virtual environment]
│
├── 📄 app.py                              [Streamlit dashboard - existant]
├── 📄 requirements.txt                    [Dependencies fusionnées]
├── 📄 README.md                           [Project README]
├── 📄 LICENSE
└── 📁 .git/
```

---

## 📊 Comparaison Avant / Après

### AVANT Intégration
```
02_ML_Engineering/
├── data/         → Données brutes/traitées
├── models/       → Modèles .joblib statiques
└── reports/      → Rapports statiques

❌ Pas d'orchestration
❌ Pas d'API de prédiction
❌ Pas de monitoring
❌ Entraînement manuel
```

### APRÈS Intégration
```
02_ML_Engineering/      ← Inchangé, réutilisé
│
mlops_workshop/         ← Nouveau
├── config.py           → Référence tous les chemins
├── src/                → Code réutilisable
├── api.py              → REST API (8000)
├── monitoring/         → Prometheus + Grafana
└── docker-compose.yml  → 5 services

E_Commerce__airflow_Orchestration/
├── dags/
│   └── mlops_dag.py    → Orchestration quotidienne

✅ Pipeline automatisée
✅ API de prédiction en temps réel
✅ Monitoring avec Grafana
✅ Entraînement orchestré
✅ MLFlow tracking
✅ Modèles versionnés
```

---

## 🎯 Fichiers Clés à Créer

### 1️⃣ Configuration Centralisée
```
mlops_workshop/config.py
→ Définit tous les chemins
→ Référence 02_ML_Engineering/
→ Configure les services (MLFlow, API, etc)
```

### 2️⃣ Data Loading
```
mlops_workshop/src/data_loader.py
→ Charge desde 02_ML_Engineering/data/
→ Gère raw et processed
→ Logging détaillé
```

### 3️⃣ ML Pipeline
```
mlops_workshop/main.py
→ Orchestre train → predict → retrain
→ Intègre MLFlow
→ Sauvegarde les modèles
```

### 4️⃣ REST API
```
mlops_workshop/api.py
→ 5 endpoints (health, models, predict, metrics, data-info)
→ Charge les modèles au démarrage
→ Métriques Prometheus
```

### 5️⃣ Orchestration Airflow
```
E_Commerce__airflow_Orchestration/dags/mlops_dag.py
→ DAG quotidienne
→ Vérifie données → entraîne → valide → monitor
```

---

## 🔄 Chemins d'Accès Importants

```python
# À partir de config.py
PROJECT_ROOT = Path(__file__).parent.parent
# = .../Esprit_PI_ERPBI_6_2025_2026_E_Commerce/

DATA_RAW_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "raw"
# = .../02_ML_Engineering/data/raw/

DATA_PROCESSED_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "processed"
# = .../02_ML_Engineering/data/processed/

MODELS_PATH = PROJECT_ROOT / "02_ML_Engineering" / "models"
# = .../02_ML_Engineering/models/

MLOPS_ROOT = Path(__file__).parent
# = .../mlops_workshop/

MLOPS_LOGS = MLOPS_ROOT / "logs"
# = .../mlops_workshop/logs/
```

---

## 🚀 Services Déployés (Docker Compose)

```
Service         | Port  | Fonction
────────────────┼───────┼────────────────────────────
mlflow          | 5000  | ML experiment tracking
trainer         | -     | Model training (batch)
api             | 8000  | FastAPI predictions
prometheus      | 9090  | Metrics collection
grafana         | 3000  | Dashboards & monitoring
```

---

## 📈 Flux de Travail Quotidien

```
02:00 AM ─────────────────────────────────────────────
  │
  ├─→ Airflow DAG esprit_pi_mlops_pipeline déclenché
  │
  ├─→ Task 1: Check Data
  │   └─→ Vérifier les données Talend (CSV dans 02_ML_Engineering/)
  │
  ├─→ Task 2: Train Models
  │   ├─→ Charger données depuis data/processed/
  │   ├─→ Prétraitement
  │   ├─→ Entraîner modèles
  │   ├─→ Sauvegarder dans 02_ML_Engineering/models/
  │   └─→ Log dans MLFlow
  │
  ├─→ Task 3: Validate Models
  │   └─→ Vérifier que les modèles chargent correctement
  │
  ├─→ Task 4: Health Check API
  │   └─→ Vérifier que l'API répond (localhost:8000)
  │
  ├─→ Task 5: Log MLFlow Metrics
  │   └─→ Récupérer les métriques d'entraînement
  │
  └─→ ✅ Pipeline complétée
```

---

## 💡 Bonnes Pratiques

### 1. Chemins
```python
# ❌ MAUVAIS
model = joblib.load("/absolute/path/to/model.joblib")

# ✅ BON
from config import MODELS_PATH
model = joblib.load(MODELS_PATH / "model.joblib")
```

### 2. Configuration
```python
# ❌ MAUVAIS
mlflow_uri = "http://localhost:5000"

# ✅ BON
from config import MLFLOW_TRACKING_URI
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
```

### 3. Logging
```python
# ❌ MAUVAIS
print("Training started")

# ✅ BON
logger.info("🔨 Training started...")
```

### 4. Error Handling
```python
# ❌ MAUVAIS
df = pd.read_csv(filepath)

# ✅ BON
if not filepath.exists():
    raise FileNotFoundError(f"File not found: {filepath}")
df = pd.read_csv(filepath)
```

---

## 📚 Documentation Associée

- [MLOPS_INTEGRATION_GUIDE.md](./MLOPS_INTEGRATION_GUIDE.md) - Guide complet d'intégration
- [QUICKSTART.md](./QUICKSTART.md) - Démarrage rapide
- [ARCHITECTURE.md](./ARCHITECTURE.md) - Architecture détaillée
- `config.py` - Configuration centralisée
- `src/data_loader.py` - Chargement des données
- `src/preprocessing.py` - Prétraitement
- `src/model_training.py` - Entraînement
- `src/metrics.py` - Évaluation

---

## ✅ Checklist d'Intégration

- [ ] Dossier `mlops_workshop/` créé
- [ ] `config.py` créé et testable
- [ ] `src/` avec les 5 modules
- [ ] `main.py` pour la pipeline
- [ ] `api.py` pour l'API FastAPI
- [ ] `docker-compose.yml` configuré
- [ ] `mlops_dag.py` dans Airflow
- [ ] Tests dans `tests/`
- [ ] Monitoring configuré
- [ ] Documentation complète
- [ ] Quick start fonctionne
- [ ] Docker compose fonctionne
- [ ] DAG visible dans Airflow

---

## 🎓 Prochaines Étapes

1. **Immédiat**: Suivre QUICKSTART.md
2. **Court terme**: Configurer et tester localement
3. **Moyen terme**: Déployer Docker Compose
4. **Long terme**: Intégrer avec Kubernetes
5. **Production**: CI/CD + Monitoring avancé

---

## 📞 Support & Questions

- Configuration: Voir `config.py`
- Architecture: Voir `ARCHITECTURE.md`
- Démarrage: Voir `QUICKSTART.md`
- Intégration: Voir `MLOPS_INTEGRATION_GUIDE.md`
- Logs: `mlops_workshop/logs/`

---

**Statut**: ✅ Prêt pour intégration
**Dernière mise à jour**: 2026-04-26
**Version**: 1.0.0
