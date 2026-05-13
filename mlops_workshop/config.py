# config.py - Configuration centralisée pour MLOps Integration
import os
from pathlib import Path
from typing import Dict, Any

# ============= RACINE DU PROJET =============
PROJECT_ROOT = Path(__file__).parent.parent

# ============= CHEMINS DONNÉES & MODÈLES EXISTANTS =============
# Docker-aware DATA PATHS
if os.path.exists("/data"):
    DATA_RAW_PATH = Path("/data/raw")
    DATA_PROCESSED_PATH = Path("/data/processed")
else:
    DATA_RAW_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "raw"
    DATA_PROCESSED_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "processed"

# Docker-aware MODELS_PATH
if os.path.exists("/models"):
    MODELS_PATH = Path("/models")
else:
    MODELS_PATH = PROJECT_ROOT / "02_ML_Engineering" / "models"

# ============= CHEMINS MLOPS =============
MLOPS_ROOT = Path(__file__).parent
MLOPS_LOGS = MLOPS_ROOT / "logs"
MLOPS_MODELS = MLOPS_ROOT / "models"
MLOPS_NOTEBOOKS = MLOPS_ROOT / "notebooks"

# Créer les dossiers s'ils n'existent pas
for path in [MLOPS_LOGS, MLOPS_MODELS, MLOPS_NOTEBOOKS]:
    path.mkdir(exist_ok=True, parents=True)

# ============= CONFIGURATION MLFLOW =============
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MLFLOW_EXPERIMENT_NAME = "ESPRIT_PI_E-Commerce"
MLFLOW_REGISTRY_URI = os.getenv("MLFLOW_REGISTRY_URI", MLFLOW_TRACKING_URI)

# ============= CONFIGURATION API =============
API_PORT = int(os.getenv("API_PORT", 8000))
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_WORKERS = int(os.getenv("API_WORKERS", 4))
API_RELOAD = os.getenv("API_RELOAD", "False") == "True"

# ============= CONFIGURATION MONITORING =============
PROMETHEUS_PORT = int(os.getenv("PROMETHEUS_PORT", 9090))
PROMETHEUS_METRICS_PORT = int(os.getenv("PROMETHEUS_METRICS_PORT", 8001))
GRAFANA_PORT = int(os.getenv("GRAFANA_PORT", 3000))

# ============= CONFIGURATION AIRFLOW =============
AIRFLOW_HOME = PROJECT_ROOT / "E_Commerce__airflow_Orchestration"
AIRFLOW_DAGS_FOLDER = AIRFLOW_HOME / "dags"
AIRFLOW_LOGS_FOLDER = AIRFLOW_HOME / "logs"

# ============= CONFIGURATION ENVIRONNEMENT =============
ENV = os.getenv("ENV", "development")  # development, staging, production
DEBUG = ENV == "development"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ============= CONFIGURATION MODÈLES =============
MODELS_CONFIG: Dict[str, Dict[str, Any]] = {
    "regression_revenue": {
        "path": MODELS_PATH / "regression_revenue_model.joblib",
        "description": "Régression - Prévision de revenus",
        "input_shape": None,
        "output_shape": (1,)
    },
    "classification_segment": {
        "path": MODELS_PATH / "classification_segment_model.joblib",
        "description": "Classification - Segmentation clients",
        "input_shape": None,
        "output_shape": (1,)
    },
    "clustering": {
        "path": MODELS_PATH / "clustering_model.joblib",
        "description": "Clustering - Segmentation non supervisée",
        "input_shape": None,
        "output_shape": (1,)
    },
    "clustering_scaler": {
        "path": MODELS_PATH / "clustering_scaler.joblib",
        "description": "Scaler pour clustering",
        "input_shape": None,
        "output_shape": None
    },
    "user_similarity": {
        "path": MODELS_PATH / "user_similarity_df.joblib",
        "description": "Matrice de similarité utilisateurs",
        "input_shape": None,
        "output_shape": None
    },
    "user_item_matrix": {
        "path": MODELS_PATH / "user_item_matrix.joblib",
        "description": "Système de recommandation - Matrice utilisateur-article",
        "input_shape": None,
        "output_shape": None
    }
}

# ============= CONFIGURATION ML TRAINING =============
TRAIN_TEST_SPLIT = 0.2
RANDOM_STATE = 42
CROSS_VALIDATION_FOLDS = 5
MODEL_TIMEOUT = 3600  # 1 heure en secondes

# ============= CONFIGURATION PREPROCESSING =============
MISSING_VALUE_THRESHOLD = 0.5  # Supprimer colonnes avec > 50% valeurs manquantes
OUTLIER_METHOD = "iqr"  # "iqr" ou "zscore"
OUTLIER_THRESHOLD = 3.0  # Pour zscore

# ============= CONFIGURATION DATA =============
DATA_SAMPLE_SIZE = None  # None = utiliser tout / sinon nombre de lignes pour test
DATA_RANDOM_STATE = 42

# ============= CHEMINS DE DONNÉES TALEND =============
TALEND_OUTPUT_PATHS = {
    "fact_activite": DATA_RAW_PATH / "fact_activite.csv",
    "dataset_ml": DATA_PROCESSED_PATH / "dataset_ml.csv",
    "dataset_ml_features": DATA_PROCESSED_PATH / "dataset_ml_features.csv"
}

# ============= FONCTION UTILITAIRE =============
def get_all_config() -> Dict[str, Any]:
    """Retourner toute la configuration"""
    return {
        "project_root": str(PROJECT_ROOT),
        "environment": ENV,
        "debug": DEBUG,
        "log_level": LOG_LEVEL,
        "data_paths": {
            "raw": str(DATA_RAW_PATH),
            "processed": str(DATA_PROCESSED_PATH),
            "models": str(MODELS_PATH),
            "reports": str(REPORTS_PATH),
        },
        "mlops_paths": {
            "root": str(MLOPS_ROOT),
            "logs": str(MLOPS_LOGS),
            "models": str(MLOPS_MODELS),
            "notebooks": str(MLOPS_NOTEBOOKS),
        },
        "mlflow": {
            "tracking_uri": MLFLOW_TRACKING_URI,
            "experiment_name": MLFLOW_EXPERIMENT_NAME,
            "registry_uri": MLFLOW_REGISTRY_URI,
        },
        "api": {
            "host": API_HOST,
            "port": API_PORT,
            "workers": API_WORKERS,
            "reload": API_RELOAD,
        },
        "monitoring": {
            "prometheus_port": PROMETHEUS_PORT,
            "grafana_port": GRAFANA_PORT,
        },
        "models": MODELS_CONFIG,
    }

if __name__ == "__main__":
    import json
    print(json.dumps(get_all_config(), indent=2, default=str))
