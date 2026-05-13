# mlops_workshop/ARCHITECTURE.md
# 🏗️ Architecture d'Intégration MLOps

## Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────┐
│              ESPRIT_PI E-COMMERCE PROJECT                   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Orchestration Airflow                         │  │
│  │  (E_Commerce__airflow_Orchestration/dags/)            │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────┐   │  │
│  │  │  DAG: esprit_pi_mlops_pipeline               │   │  │
│  │  │  Schedule: Daily @ 2AM                       │   │  │
│  │  │  Tasks:                                      │   │  │
│  │  │    ├── Check Data                            │   │  │
│  │  │    ├── Train Models                          │   │  │
│  │  │    ├── Validate Models                       │   │  │
│  │  │    ├── Health Check API                      │   │  │
│  │  │    └── Log MLFlow Metrics                    │   │  │
│  │  └──────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────┘  │
│           │                              │                  │
│           ▼                              ▼                  │
│  ┌──────────────────────┐     ┌──────────────────────┐    │
│  │ MLOps Workshop       │     │ 02_ML_Engineering    │    │
│  │ (Local/Docker Dev)   │     │ (Data & Models)      │    │
│  │                      │     │                      │    │
│  │ ├── config.py        │     │ ├── data/            │    │
│  │ ├── main.py          │     │ │   ├── raw/         │    │
│  │ ├── api.py           │     │ │   └── processed/   │    │
│  │ ├── src/             │     │ ├── models/          │    │
│  │ │   ├── data_loader  ├─────>─│   ├── *.joblib    │    │
│  │ │   ├── preprocessing│     │ └── reports/        │    │
│  │ │   ├── training     │     └──────────────────────┘    │
│  │ │   └── metrics      │                                  │
│  │ ├── monitoring/      │                                  │
│  │ │   ├── prometheus   │                                  │
│  │ │   └── grafana      │                                  │
│  │ ├── docker-compose   │                                  │
│  │ └── tests/           │                                  │
│  └──────────────────────┘                                  │
│           │                                                 │
│           ▼                                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Docker Services                            │  │
│  │                                                       │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐      │  │
│  │  │ Trainer    │ │    API     │ │   MLFlow   │      │  │
│  │  │ Container  │ │ Container  │ │ Container  │      │  │
│  │  │            │ │            │ │            │      │  │
│  │  │ Trains     │ │ FastAPI    │ │ Tracking & │      │  │
│  │  │ Models     │ │ :8000      │ │ Registry   │      │  │
│  │  │            │ │            │ │ :5000      │      │  │
│  │  └────────────┘ └────────────┘ └────────────┘      │  │
│  │                                                       │  │
│  │  ┌────────────┐ ┌────────────────────────────────┐  │  │
│  │  │ Prometheus │ │       Grafana                  │  │  │
│  │  │ :9090      │ │       :3000                    │  │  │
│  │  │            │ │       (admin/esprit123)        │  │  │
│  │  │ Metrics    │ │       Dashboards               │  │  │
│  │  │ Scraping   │ │       & Monitoring             │  │  │
│  │  └────────────┘ └────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Flux de Données - Détail

### 1. ETL & Data Extraction
```
┌──────────────────┐
│  Talend Jobs     │
│  (50+ JARs)      │
│  Database Export │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  02_ML_Engineering/data/raw/             │
│  - fact_activite.csv                     │
│  - Données brutes de la base de données  │
└────────┬─────────────────────────────────┘
```

### 2. Data Loading & Preprocessing
```
┌──────────────────────────────────────────┐
│  main.py: load_training_data()           │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  src/data_loader.py                      │
│  - load_raw_data()                       │
│  - load_processed_data()                 │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  src/preprocessing.py                    │
│  - handle_missing_values()               │
│  - remove_outliers()                     │
│  - feature_scaling()                     │
│  - feature_engineering()                 │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  02_ML_Engineering/data/processed/       │
│  - dataset_ml_features.csv               │
│  - Données nettoyées & transformées      │
└────────┬─────────────────────────────────┘
```

### 3. Model Training & Evaluation
```
┌──────────────────────────────────────────┐
│  main.py: train_model()                  │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  src/model_training.py                   │
│  - train_regression()                    │
│  - train_classification()                │
│  - train_clustering()                    │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  src/metrics.py                          │
│  - evaluate_regression()                 │
│  - evaluate_classification()             │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  MLFlow Tracking                         │
│  - Log parameters                        │
│  - Log metrics                           │
│  - Save model artifacts                  │
└────────┬─────────────────────────────────┘
```

### 4. Model Registry & Persistence
```
┌──────────────────────────────────────────┐
│  02_ML_Engineering/models/               │
│  - regression_revenue_model.joblib       │
│  - classification_segment_model.joblib   │
│  - clustering_model.joblib               │
│  - user_item_matrix.joblib               │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  api.py: load_models() [startup]         │
│  Charge tous les modèles en mémoire      │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  FastAPI Endpoints                       │
│  - GET /health                           │
│  - GET /models                           │
│  - POST /predict                         │
│  - GET /metrics (Prometheus)             │
└────────┬─────────────────────────────────┘
```

### 5. Monitoring & Observability
```
┌──────────────────────────────────────────┐
│  FastAPI Metrics (prometheus_client)     │
│  - prediction_counter                    │
│  - prediction_latency                    │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  Prometheus                              │
│  - Scrape metrics every 10s              │
│  - Time-series database                  │
└────────┬─────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────┐
│  Grafana Dashboards                      │
│  - API Performance                       │
│  - Model Accuracy                        │
│  - Prediction Latency                    │
│  - Resource Usage                        │
└──────────────────────────────────────────┘
```

---

## 📊 Composants Clés

### 1. Configuration (`config.py`)
- Chemin centralisé pour tous les chemins
- Variables d'environnement
- Configuration MLFlow, API, Prometheus
- Dictionnaire des modèles disponibles

### 2. Data Layer (`src/data_loader.py`)
- Charge depuis `02_ML_Engineering/data/`
- Support pour raw et processed data
- Listage et introspection des données
- Gestion d'erreurs robuste

### 3. ML Pipeline (`main.py`)
- Orchestration complète du flux ML
- Logging détaillé
- Intégration MLFlow
- Gestion des exceptions

### 4. REST API (`api.py`)
- FastAPI avec 5 endpoints
- Chargement des modèles au démarrage
- Métriques Prometheus
- Health checks

### 5. Docker Compose
- 5 services coordinés
- Volumes partagés avec projet existant
- Orchestration réseau
- Gestion des variables d'environnement

### 6. Airflow DAG (`mlops_dag.py`)
- Orchestration quotidienne
- Task groups organisées
- Validation multi-étapes
- Retry & error handling

---

## 🔗 Points d'Intégration

### Avec 02_ML_Engineering/
```python
# config.py pointe vers ces dossiers
MODELS_PATH = PROJECT_ROOT / "02_ML_Engineering" / "models"
DATA_PROCESSED_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "processed"
DATA_RAW_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "raw"

# DataLoader utilise ces chemins pour charger les données
loader = DataLoader()
df = loader.load_processed_data("dataset_ml_features.csv")
```

### Avec E_Commerce__airflow_Orchestration/
```python
# DAG Airflow déclenche la pipeline MLOps
# mlops_dag.py dans dags/ folder
# Exécution quotidienne @ 2 AM

# Airflow orchestrera:
# 1. Vérification des données Talend
# 2. Entraînement des modèles
# 3. Validation
# 4. Monitoring
```

### Avec Notebooks Existants/
```
# Les notebooks existent et sont utilisés pour l'exploration
# MLOps les complète avec une pipeline opérationnelle
# La boucle est: Exploration → MLOps Pipeline → Production
```

---

## 🚀 Déploiement - Architecture

### Development
```
Your Machine
├── Python venv
├── FastAPI (8000)
├── MLFlow (5000)
└── Local filesystem
```

### Docker Compose (Staging)
```
Host Machine
├── Trainer Container (ML Training)
├── API Container (FastAPI 8000)
├── MLFlow Container (5000)
├── Prometheus Container (9090)
├── Grafana Container (3000)
└── Shared volumes
```

### Production (Future)
```
Kubernetes Cluster
├── Trainer Pod (CronJob)
├── API Pod (Deployment)
├── MLFlow Pod (StatefulSet)
├── Prometheus (StatefulSet)
├── Grafana (Deployment)
└── Persistent Volumes
```

---

## 📈 Scaling Considerations

1. **Data Growth**: DataLoader optimisé pour fichiers CSV volumineux
2. **Model Growth**: Modèles stockés dans joblib avec versioning MLFlow
3. **Request Growth**: FastAPI + Gunicorn pour production
4. **Monitoring**: Prometheus + Grafana scalable
5. **Orchestration**: Airflow avec Executor distribué

---

## 🔐 Security Notes

- Variables d'environnement pour les secrets
- Volumes Read-Only où possible
- Network isolation en Docker
- MLFlow registry avec contrôle d'accès (future)
- API auth tokens (future: JWT)
