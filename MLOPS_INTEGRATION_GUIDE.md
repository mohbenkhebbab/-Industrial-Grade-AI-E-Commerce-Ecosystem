# 🔗 Guide d'Intégration MLOps Workshop → ESPRIT_PI E-Commerce

## 📋 Vue d'ensemble

Ce guide explique comment intégrer un dossier **MLOps Workshop** avec votre projet ESPRIT_PI existant pour créer une pipeline ML complète, orchestrée et monitorée.

---

## 🏗️ Architecture d'Intégration

```
Esprit_PI_ERPBI_6_2025_2026_E_Commerce/
│
├── 📁 02_ML_Engineering/              [EXISTING] Modèles & Données ML
│   ├── data/
│   │   ├── raw/          ← Données brutes
│   │   └── processed/    ← Données traitées
│   └── models/           ← Modèles entraînés (.joblib)
│
├── 📁 mlops_workshop/                 [NEW] Infrastructure MLOps
│   ├── 📄 main.py         ← Pipeline ML (train, predict, retrain)
│   ├── 📄 api.py          ← FastAPI REST (port 8000)
│   ├── 📄 docker-compose.yml
│   ├── 📁 monitoring/     ← Prometheus + Grafana
│   ├── 📁 tests/
│   └── 📁 notebooks/
│
├── 📁 E_Commerce__airflow_Orchestration/  [EXISTING] Orchestration
│   ├── dags/
│   │   ├── talend_etl_pipeline.py     ← ETL Talend
│   │   └── mlops_dag.py               ← [NEW] DAG MLOps
│   └── scripts/
│
└── 📁 notebooks/                      [EXISTING] Exploration
    └── [Notebooks ML existants]
```

---

## 🔄 Flux de Données

```
1. TALEND/ETL (Airflow)
        ↓
   02_ML_Engineering/data/raw/ (CSV)
        ↓
   MLOps Pipeline (mlops_workshop/main.py)
        ↓
   Preprocessing + Feature Engineering
        ↓
   Model Training / Prediction
        ↓
   02_ML_Engineering/models/ (Modèles .joblib)
        ↓
   MLOps API (FastAPI - port 8000)
        ↓
   REST Endpoints + Monitoring (Prometheus/Grafana)
```

---

## 📁 Structure Détaillée du MLOps Workshop

```
mlops_workshop/
│
├── 📄 api.py                      # FastAPI - REST API (port 8000)
├── 📄 main.py                     # Pipeline ML principal
├── 📄 config.py                   # [NEW] Configuration centralisée
├── 📄 Makefile                    # Commandes dev (setup, test, run)
├── 📄 Dockerfile                  # Multi-stage Docker
├── 📄 docker-compose.yml          # 5 services: mlflow, trainer, api, prometheus, grafana
│
├── 📄 requirements.txt            # Dépendances Python
├── 📄 requirements-docker.txt     # Dépendances Docker
├── 📄 setup.cfg                   # Config pytest, flake8, isort, black
│
├── 📁 src/                        # [NEW] Code source organisé
│   ├── __init__.py
│   ├── data_loader.py             # Charger depuis ../02_ML_Engineering/
│   ├── preprocessing.py
│   ├── model_training.py
│   ├── model_inference.py
│   └── metrics.py
│
├── 📁 monitoring/
│   ├── prometheus.yml
│   ├── grafana-datasource.yml
│   ├── grafana-dashboard-provider.yml
│   └── iris-dashboard.json        # Dashboard personnalisé
│
├── 📁 notebooks/
│   ├── 09_Integration_Dataset_Models.ipynb
│   └── 10_MLOps_Pipeline_Demo.ipynb
│
├── 📁 tests/
│   ├── test_api.py
│   ├── test_pipeline.py
│   └── test_data_loader.py        # [NEW]
│
└── 📁 logs/                       # Logs d'exécution
```

---

## 🚀 Étapes d'Intégration

### **Étape 1 : Créer la structure du dossier MLOps**

```bash
# À partir de la racine du projet ESPRIT_PI
mkdir mlops_workshop
cd mlops_workshop
mkdir -p src monitoring notebooks tests logs
touch config.py data_loader.py main.py api.py
```

---

### **Étape 2 : Configuration Centralisée** (`config.py`)

```python
# mlops_workshop/config.py
import os
from pathlib import Path

# Racine du projet ESPRIT_PI
PROJECT_ROOT = Path(__file__).parent.parent

# Chemins vers les données et modèles existants
DATA_RAW_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "raw"
DATA_PROCESSED_PATH = PROJECT_ROOT / "02_ML_Engineering" / "data" / "processed"
MODELS_PATH = PROJECT_ROOT / "02_ML_Engineering" / "models"
REPORTS_PATH = PROJECT_ROOT / "02_ML_Engineering" / "reports"

# Chemins dans MLOps
MLOPS_ROOT = PROJECT_ROOT / "mlops_workshop"
MLOPS_LOGS = MLOPS_ROOT / "logs"
MLOPS_MODELS = MLOPS_ROOT / "models"  # Sauvegarde locale des modèles

# Configuration MLFlow
MLFLOW_TRACKING_URI = "http://localhost:5000"  # Service MLFlow dans docker-compose
MLFLOW_EXPERIMENT_NAME = "ESPRIT_PI_E-Commerce"

# Configuration API
API_PORT = 8000
API_HOST = "0.0.0.0"

# Configuration Prometheus
PROMETHEUS_PORT = 9090
PROMETHEUS_METRICS_PORT = 8001  # Port des métriques dans l'API

# Configuration Grafana
GRAFANA_PORT = 3000

# Modèles à charger
MODELS_CONFIG = {
    "regression_revenue": {
        "path": MODELS_PATH / "regression_revenue_model.joblib",
        "description": "Régression - Prévision de revenus"
    },
    "classification_segment": {
        "path": MODELS_PATH / "classification_segment_model.joblib",
        "description": "Classification - Segmentation clients"
    },
    "clustering": {
        "path": MODELS_PATH / "clustering_model.joblib",
        "description": "Clustering - Segmentation non supervisée"
    },
    "recommendation": {
        "path": MODELS_PATH / "user_item_matrix.joblib",
        "description": "Système de recommandation"
    }
}

# Configuration Airflow
AIRFLOW_HOME = PROJECT_ROOT / "E_Commerce__airflow_Orchestration"
AIRFLOW_DAGS_FOLDER = AIRFLOW_HOME / "dags"

# Environnement
ENV = os.getenv("ENV", "development")  # development, staging, production
DEBUG = ENV == "development"
```

---

### **Étape 3 : Chargeur de Données** (`data_loader.py`)

```python
# mlops_workshop/src/data_loader.py
import pandas as pd
import numpy as np
from pathlib import Path
from config import (
    DATA_RAW_PATH, 
    DATA_PROCESSED_PATH,
    MODELS_PATH
)
import logging

logger = logging.getLogger(__name__)

class DataLoader:
    """Charge les données depuis le dossier 02_ML_Engineering"""
    
    @staticmethod
    def load_raw_data(filename: str) -> pd.DataFrame:
        """Charge les données brutes"""
        filepath = DATA_RAW_PATH / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Fichier non trouvé: {filepath}")
        
        df = pd.read_csv(filepath)
        logger.info(f"✅ Données brutes chargées: {filename} ({df.shape})")
        return df
    
    @staticmethod
    def load_processed_data(filename: str) -> pd.DataFrame:
        """Charge les données traitées"""
        filepath = DATA_PROCESSED_PATH / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Fichier non trouvé: {filepath}")
        
        df = pd.read_csv(filepath)
        logger.info(f"✅ Données traitées chargées: {filename} ({df.shape})")
        return df
    
    @staticmethod
    def load_all_available_data():
        """Charge toutes les données disponibles"""
        data = {}
        
        # Données brutes
        for file in DATA_RAW_PATH.glob("*.csv"):
            data[f"raw_{file.stem}"] = pd.read_csv(file)
            logger.info(f"  ├─ {file.name}")
        
        # Données traitées
        for file in DATA_PROCESSED_PATH.glob("*.csv"):
            data[f"processed_{file.stem}"] = pd.read_csv(file)
            logger.info(f"  ├─ {file.name}")
        
        logger.info(f"✅ Total: {len(data)} datasets chargés")
        return data
    
    @staticmethod
    def list_available_files():
        """Liste les fichiers disponibles"""
        files = {
            "raw": list(DATA_RAW_PATH.glob("*.csv")),
            "processed": list(DATA_PROCESSED_PATH.glob("*.csv"))
        }
        return files

# Exemple d'utilisation
if __name__ == "__main__":
    loader = DataLoader()
    
    # Lister les fichiers
    files = loader.list_available_files()
    print("📁 Fichiers disponibles:")
    for category, file_list in files.items():
        print(f"\n{category.upper()}:")
        for f in file_list:
            print(f"  - {f.name}")
    
    # Charger les données
    print("\n📊 Chargement des données...")
    all_data = loader.load_all_available_data()
```

---

### **Étape 4 : Pipeline ML Modifié** (`main.py`)

```python
# mlops_workshop/main.py
import logging
import joblib
import pandas as pd
from pathlib import Path
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
import mlflow

from config import (
    MODELS_PATH, MLOPS_MODELS, MLOPS_LOGS,
    DATA_PROCESSED_PATH, MLFLOW_TRACKING_URI,
    MLFLOW_EXPERIMENT_NAME, ENV
)
from src.data_loader import DataLoader
from src.preprocessing import Preprocessor
from src.model_training import ModelTrainer
from src.metrics import MetricsCalculator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(MLOPS_LOGS / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration MLFlow
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
mlflow.set_experiment(MLFLOW_EXPERIMENT_NAME)

class MLOpsTrainer:
    """Pipeline ML pour ESPRIT_PI E-Commerce"""
    
    def __init__(self):
        self.data_loader = DataLoader()
        self.preprocessor = Preprocessor()
        self.trainer = ModelTrainer()
        self.metrics_calc = MetricsCalculator()
    
    def load_training_data(self):
        """Charge les données d'entraînement"""
        logger.info("📊 Chargement des données...")
        
        # Charger les données traitées
        df = self.data_loader.load_processed_data("dataset_ml_features.csv")
        
        logger.info(f"  ├─ Shape: {df.shape}")
        logger.info(f"  ├─ Colonnes: {df.columns.tolist()}")
        logger.info(f"  └─ Mémoire: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        return df
    
    def preprocess(self, df):
        """Prétraitement"""
        logger.info("🔧 Prétraitement...")
        df = self.preprocessor.handle_missing_values(df)
        df = self.preprocessor.remove_outliers(df)
        df = self.preprocessor.feature_engineering(df)
        logger.info(f"  └─ Shape après preprocessing: {df.shape}")
        return df
    
    def train_model(self, X_train, y_train, X_test, y_test, run_name="default_run"):
        """Entraîne les modèles"""
        with mlflow.start_run(run_name=run_name):
            logger.info(f"🚀 Entraînement des modèles (run: {run_name})...")
            
            # Log des paramètres
            mlflow.log_param("dataset_shape", str(X_train.shape))
            mlflow.log_param("test_size", 0.2)
            mlflow.log_param("environment", ENV)
            
            # Entraîner les modèles
            models = {}
            models["regression"] = self.trainer.train_regression(X_train, y_train)
            models["classification"] = self.trainer.train_classification(X_train, y_train)
            
            # Évaluation
            for model_name, model in models.items():
                metrics = self.metrics_calc.evaluate_model(model, X_test, y_test)
                logger.info(f"  ├─ {model_name}: {metrics}")
                
                # Log des métriques
                for metric_name, value in metrics.items():
                    mlflow.log_metric(f"{model_name}_{metric_name}", value)
            
            # Sauvegarde
            for model_name, model in models.items():
                path = MLOPS_MODELS / f"{model_name}_model.joblib"
                joblib.dump(model, path)
                logger.info(f"  └─ Modèle sauvegardé: {path}")
                
                # Log du modèle dans MLFlow
                mlflow.sklearn.log_model(model, f"{model_name}_model")
        
        return models
    
    def run_pipeline(self):
        """Pipeline complète"""
        logger.info("=" * 60)
        logger.info("🎯 MLOPS PIPELINE - ESPRIT_PI E-COMMERCE")
        logger.info("=" * 60)
        
        try:
            # 1. Charger les données
            df = self.load_training_data()
            
            # 2. Prétraitement
            df = self.preprocess(df)
            
            # 3. Préparer les features et target
            X = df.drop("target_column", axis=1)  # À adapter selon vos données
            y = df["target_column"]
            
            # 4. Split train/test
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            logger.info(f"  ├─ Train shape: {X_train.shape}")
            logger.info(f"  └─ Test shape: {X_test.shape}")
            
            # 5. Entraîner
            models = self.train_model(
                X_train, y_train, X_test, y_test,
                run_name=f"esprit_pi_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            
            logger.info("=" * 60)
            logger.info("✅ PIPELINE COMPLÉTÉE AVEC SUCCÈS!")
            logger.info("=" * 60)
            
            return models
        
        except Exception as e:
            logger.error(f"❌ Erreur: {str(e)}")
            mlflow.end_run()
            raise

if __name__ == "__main__":
    trainer = MLOpsTrainer()
    trainer.run_pipeline()
```

---

### **Étape 5 : API FastAPI Modifiée** (`api.py`)

```python
# mlops_workshop/api.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest
import joblib
import logging
from datetime import datetime
import json

from config import (
    MODELS_PATH, API_PORT, MLOPS_MODELS,
    PROMETHEUS_METRICS_PORT
)
from src.data_loader import DataLoader

logger = logging.getLogger(__name__)

# Initialiser FastAPI
app = FastAPI(
    title="ESPRIT_PI ML API",
    description="API MLOps pour E-Commerce ESPRIT_PI",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus Metrics
prediction_counter = Counter(
    'predictions_total', 
    'Total predictions made',
    ['model_name', 'status']
)
prediction_latency = Histogram(
    'prediction_latency_seconds',
    'Prediction latency in seconds',
    ['model_name']
)

# Charger les modèles au démarrage
loaded_models = {}

@app.on_event("startup")
async def load_models():
    """Charge les modèles au démarrage"""
    logger.info("📦 Chargement des modèles...")
    
    for model_name, config in MODELS_CONFIG.items():
        try:
            path = config["path"]
            if path.exists():
                loaded_models[model_name] = joblib.load(path)
                logger.info(f"  ✅ {model_name}")
            else:
                logger.warning(f"  ⚠️ {model_name} non trouvé: {path}")
        except Exception as e:
            logger.error(f"  ❌ Erreur chargement {model_name}: {str(e)}")

# Schémas Pydantic
class PredictionRequest(BaseModel):
    model_name: str
    features: dict
    
class PredictionResponse(BaseModel):
    model_name: str
    prediction: float
    timestamp: str
    confidence: float = None

# Endpoints

@app.get("/health")
async def health_check():
    """Vérifier la santé de l'API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "models_loaded": list(loaded_models.keys())
    }

@app.get("/models")
async def list_models():
    """Lister les modèles disponibles"""
    return {
        "models": [
            {
                "name": name,
                "description": MODELS_CONFIG[name]["description"],
                "status": "loaded" if name in loaded_models else "not_loaded"
            }
            for name in MODELS_CONFIG.keys()
        ]
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """Faire une prédiction"""
    model_name = request.model_name
    features = request.features
    
    if model_name not in loaded_models:
        raise HTTPException(
            status_code=404,
            detail=f"Modèle '{model_name}' non trouvé"
        )
    
    try:
        model = loaded_models[model_name]
        # Adapter selon votre structure
        import pandas as pd
        X = pd.DataFrame([features])
        
        prediction = model.predict(X)[0]
        
        prediction_counter.labels(
            model_name=model_name,
            status="success"
        ).inc()
        
        return PredictionResponse(
            model_name=model_name,
            prediction=float(prediction),
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        prediction_counter.labels(
            model_name=model_name,
            status="error"
        ).inc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.get("/metrics")
async def metrics():
    """Endpoint Prometheus metrics"""
    return generate_latest()

@app.get("/data-info")
async def data_info():
    """Info sur les données disponibles"""
    loader = DataLoader()
    files = loader.list_available_files()
    
    return {
        "raw_datasets": [f.name for f in files["raw"]],
        "processed_datasets": [f.name for f in files["processed"]],
        "total_files": len(files["raw"]) + len(files["processed"])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=API_PORT)
```

---

### **Étape 6 : Docker Compose Modifié**

```yaml
# mlops_workshop/docker-compose.yml
version: '3.8'

services:
  # MLFlow - Tracking & Registry
  mlflow:
    image: ghcr.io/mlflow/mlflow:latest
    ports:
      - "5000:5000"
    volumes:
      - mlflow_data:/mlflow
    command: mlflow server --host 0.0.0.0 --backend-store-uri file:/mlflow --default-artifact-root /mlflow/artifacts
    environment:
      - MLFLOW_TRACKING_URI=file:/mlflow
    networks:
      - mlops_network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Trainer Service - Entraîne les modèles
  trainer:
    build: .
    volumes:
      - ../02_ML_Engineering/data:/data
      - ../02_ML_Engineering/models:/models
      - ./logs:/app/logs
      - ./models:/app/models
    environment:
      - MLFLOW_TRACKING_URI=http://mlflow:5000
      - ENV=production
      - PYTHONUNBUFFERED=1
    depends_on:
      - mlflow
    networks:
      - mlops_network
    command: python main.py
    restart: on-failure

  # FastAPI - Service API
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ../02_ML_Engineering/models:/models
      - ./logs:/app/logs
    environment:
      - MLFLOW_TRACKING_URI=http://mlflow:5000
      - ENV=production
      - PYTHONUNBUFFERED=1
    depends_on:
      - mlflow
    networks:
      - mlops_network
    command: uvicorn api:app --host 0.0.0.0 --port 8000
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Prometheus - Collecte des métriques
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    networks:
      - mlops_network
    depends_on:
      - api
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9090"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Grafana - Dashboards
  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - ./monitoring/grafana-datasource.yml:/etc/grafana/provisioning/datasources/datasource.yml
      - ./monitoring/grafana-dashboard-provider.yml:/etc/grafana/provisioning/dashboards/dashboards.yml
      - ./monitoring/iris-dashboard.json:/var/lib/grafana/dashboards/iris-dashboard.json
      - grafana_data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=esprit123
      - GF_USERS_ALLOW_SIGN_UP=false
    networks:
      - mlops_network
    depends_on:
      - prometheus
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3

networks:
  mlops_network:
    driver: bridge

volumes:
  mlflow_data:
  prometheus_data:
  grafana_data:
```

---

### **Étape 7 : Intégration avec Airflow**

```python
# E_Commerce__airflow_Orchestration/dags/mlops_dag.py
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Ajouter le chemin au MLOps
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "mlops_workshop"))

from main import MLOpsTrainer

# Configuration DAG
default_args = {
    'owner': 'mlops_team',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2026, 1, 1),
}

dag = DAG(
    'esprit_pi_mlops_pipeline',
    default_args=default_args,
    description='MLOps Pipeline pour ESPRIT_PI E-Commerce',
    schedule_interval='0 2 * * *',  # Tous les jours à 2h du matin
    catchup=False,
    tags=['mlops', 'esprit_pi', 'ecommerce']
)

def train_models():
    """Exécuter la pipeline d'entraînement"""
    trainer = MLOpsTrainer()
    models = trainer.run_pipeline()
    return {"status": "success", "models": list(models.keys())}

def health_check_api():
    """Vérifier la santé de l'API"""
    import requests
    try:
        response = requests.get("http://localhost:8000/health", timeout=10)
        return response.json()
    except Exception as e:
        raise Exception(f"API health check failed: {str(e)}")

# Tasks
train_task = PythonOperator(
    task_id='train_models',
    python_callable=train_models,
    dag=dag
)

health_check_task = PythonOperator(
    task_id='health_check_api',
    python_callable=health_check_api,
    dag=dag
)

# Orchestration
train_task >> health_check_task
```

---

### **Étape 8 : Requirements.txt Unifié**

```txt
# requirements.txt - Compatible avec 02_ML_Engineering + mlops_workshop

# Data & ML (existants)
numpy>=1.24
pandas>=2.0
matplotlib>=3.7
seaborn>=0.13
scikit-learn>=1.3
xgboost>=2.0
statsmodels>=0.14
prophet>=1.1
imbalanced-learn>=0.12

# MLOps Workshop (nouveaux)
fastapi>=0.104.0
uvicorn>=0.24.0
mlflow>=2.10.0
prometheus-client>=0.19.0
joblib>=1.3.0

# Database & API
sqlalchemy>=2.0
pyodbc>=5.0
requests>=2.31.0

# Utilities
jupyter>=1.1
jupyterlab>=4.0
openpyxl>=3.1
pyarrow>=15.0
python-dotenv>=1.0.0
pydantic>=2.0.0

# Development (optionnel)
pytest>=7.4.0
pytest-cov>=4.1.0
flake8>=6.1.0
black>=23.12.0
isort>=5.13.0
```

---

### **Étape 9 : Dockerfile Optimisé**

```dockerfile
# mlops_workshop/Dockerfile
FROM python:3.10-slim as base

WORKDIR /app

# Installer les dépendances système
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copier requirements
COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt

# ============ STAGE PRODUCTION ==============
FROM base as production

COPY . .

# Créer les dossiers nécessaires
RUN mkdir -p /app/logs /app/models

# Exposer les ports
EXPOSE 8000 8001

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Commande par défaut: API
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 🎯 Checklist d'Intégration

- [x] **1. Structure MLOps créée** dans `mlops_workshop/`
- [x] **2. Config centralisée** (`config.py`) pointant vers `02_ML_Engineering/`
- [x] **3. Data Loader** (`data_loader.py`) chargeant les données existantes
- [x] **4. Pipeline ML** (`main.py`) intégrée (MLflow tracking)
- [x] **5. API FastAPI** (`api.py`) servant les modèles
- [x] **6. Docker Compose** déployant les 5 services (mlflow, trainer, api, prometheus, grafana)
- [x] **7. Airflow DAG** (`mlops_dag.py`) orchestrant la pipeline
- [x] **8. Prometheus + Grafana** configurés pour le monitoring
- [x] **9. Web App Integration** (`app.py`) connectée à l'API
- [x] **10. Tests unitaires** créés (`tests/test_api.py`)

---

## 🚀 Commandes Pratiques

```bash
# Démarrer l'infrastructure MLOps
cd mlops_workshop
docker-compose up -d

# Voir les logs
docker-compose logs -f api
docker-compose logs -f trainer

# Accéder aux services
API:       http://localhost:8000
MLFlow:    http://localhost:5000
Prometheus: http://localhost:9090
Grafana:   http://localhost:3000 (admin/esprit123)

# Tester l'API
curl http://localhost:8000/health
curl http://localhost:8000/models
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"model_name": "regression_revenue", "features": {...}}'

# Arrêter
docker-compose down
```

---

## 📝 Fichiers à Créer/Modifier

| Fichier | Type | Statut |
|---------|------|--------|
| `mlops_workshop/config.py` | NEW | À créer |
| `mlops_workshop/src/data_loader.py` | NEW | À créer |
| `mlops_workshop/main.py` | MODIFY | À adapter |
| `mlops_workshop/api.py` | MODIFY | À adapter |
| `E_Commerce__airflow_Orchestration/dags/mlops_dag.py` | NEW | À créer |
| `mlops_workshop/docker-compose.yml` | MODIFY | À adapter |
| `requirements.txt` | MODIFY | À fusionner |

---

## 🔗 Références

- **MLFlow Docs**: https://mlflow.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Prometheus Docs**: https://prometheus.io/docs
- **Grafana Docs**: https://grafana.com/docs
- **Docker Docs**: https://docs.docker.com

---

## ⚠️ Points Importants

1. **Chemins absolus vs relatifs**: Utilisez toujours `config.py` pour les chemins
2. **MLFlow URI**: Différent en development (`file://`) et production (service)
3. **Volumes Docker**: Mappe les dossiers `02_ML_Engineering/` et `E_Commerce__airflow_Orchestration/`
4. **Modèles existants**: Chargés depuis `02_ML_Engineering/models/` via `config.MODELS_PATH`
5. **Données brutes**: Utilisables via `DataLoader` depuis le DAG Talend
6. **Monitoring**: Prometheus scrape l'API toutes les 10s

---

## 💡 Prochaines Étapes

1. ✅ Mettre en place la structure et monitoring
2. ✅ Connecter la Web App à l'API (`app.py`)
3. ✅ Configurer les environnements (.env)
4. 🚀 Lancer l'infrastructure : `cd mlops_workshop && docker-compose up -d --build`
5. 🔨 Générer les runs MLflow : `docker-compose run trainer` (à faire 2 fois pour la validation)
6. 📊 Visualiser les résultats sur Grafana et MLflow
7. 🔄 Programmer la récurrence via Airflow
