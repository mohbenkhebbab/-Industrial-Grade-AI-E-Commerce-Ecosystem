# E_Commerce__airflow_Orchestration/dags/mlops_dag.py
"""
DAG Airflow - MLOps Pipeline Integration
Exécute la pipeline ML (entraînement, prédiction, monitoring)
"""

from datetime import datetime, timedelta
from pathlib import Path
import sys

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup
import logging

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent
MLOPS_ROOT = PROJECT_ROOT / "mlops_workshop"
sys.path.insert(0, str(MLOPS_ROOT))

try:
    from config import (
        MLFLOW_TRACKING_URI,
        MODELS_PATH,
        MLOPS_LOGS
    )
    from src.data_loader import DataLoader
except Exception as e:
    logging.warning(f"⚠️ MLOps import warning: {e}")

# Logger
logger = logging.getLogger(__name__)

# ============= DEFAULT ARGS =============
default_args = {
    'owner': 'mlops_team',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
}

# ============= DAG DEFINITION =============
dag = DAG(
    'esprit_pi_mlops_pipeline',
    default_args=default_args,
    description='🚀 MLOps Pipeline - ESPRIT_PI E-Commerce',
    schedule_interval='0 2 * * *',  # Daily at 2 AM
    catchup=False,
    tags=['mlops', 'esprit_pi', 'ecommerce', 'ml'],
    max_active_runs=1,
)

# ============= PYTHON FUNCTIONS =============

def check_data_availability():
    """✅ Vérifier la disponibilité des données"""
    logger.info("📊 Checking data availability...")
    try:
        loader = DataLoader()
        info = loader.get_data_info()
        
        logger.info(f"  📁 Raw files: {info['raw_files_count']}")
        logger.info(f"  📁 Processed files: {info['processed_files_count']}")
        logger.info(f"  💾 Raw size: {info['total_raw_size_mb']} MB")
        logger.info(f"  💾 Processed size: {info['total_processed_size_mb']} MB")
        
        if info['processed_files_count'] == 0:
            raise Exception("❌ No processed data files found!")
        
        logger.info("✅ Data check passed!")
        return info
    except Exception as e:
        logger.error(f"❌ Data check failed: {str(e)}")
        raise

def train_models():
    """🔨 Entraîner les modèles ML"""
    logger.info("🔨 Starting model training...")
    try:
        # Import du trainer
        from main import MLOpsTrainer
        
        trainer = MLOpsTrainer()
        models = trainer.run_pipeline()
        
        logger.info(f"✅ Training completed. Models: {list(models.keys())}")
        return {"status": "success", "models": list(models.keys())}
    except Exception as e:
        logger.error(f"❌ Training failed: {str(e)}")
        raise

def validate_models():
    """🔍 Valider les modèles entraînés"""
    logger.info("🔍 Validating models...")
    try:
        import joblib
        
        models_info = {}
        for model_file in MODELS_PATH.glob("*.joblib"):
            model = joblib.load(model_file)
            models_info[model_file.stem] = {
                "type": str(type(model)),
                "size_kb": model_file.stat().st_size / 1024
            }
            logger.info(f"  ✅ {model_file.name}")
        
        if not models_info:
            raise Exception("No models found!")
        
        logger.info(f"✅ Validation passed for {len(models_info)} models")
        return models_info
    except Exception as e:
        logger.error(f"❌ Validation failed: {str(e)}")
        raise

def health_check_api():
    """💚 Vérifier la santé de l'API"""
    logger.info("💚 Checking API health...")
    try:
        import requests
        import json
        
        response = requests.get(
            "http://localhost:8000/health",
            timeout=10
        )
        response.raise_for_status()
        
        health_data = response.json()
        logger.info(f"  Status: {health_data.get('status')}")
        logger.info(f"  Models loaded: {len(health_data.get('models_loaded', []))}")
        
        logger.info("✅ API health check passed!")
        return health_data
    except requests.exceptions.ConnectionError:
        logger.warning("⚠️ API not running (might be expected in dev environment)")
        return {"status": "offline"}
    except Exception as e:
        logger.error(f"❌ Health check failed: {str(e)}")
        raise

def log_mlflow_experiment():
    """📊 Logger les info de l'expérience MLFlow"""
    logger.info("📊 Logging MLFlow experiment info...")
    try:
        import mlflow
        
        mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
        
        client = mlflow.tracking.MlflowClient(MLFLOW_TRACKING_URI)
        experiments = client.search_experiments()
        
        logger.info(f"  Total experiments: {len(experiments)}")
        for exp in experiments[:5]:
            logger.info(f"    - {exp.name}")
        
        logger.info("✅ MLFlow info logged")
        return {"experiments_count": len(experiments)}
    except Exception as e:
        logger.warning(f"⚠️ MLFlow logging skipped: {str(e)}")
        return {"status": "mlflow_unavailable"}

def notify_completion():
    """📢 Notifier la completion"""
    logger.info("📢 Pipeline execution completed!")
    logger.info("✅ All tasks finished successfully")
    return {"status": "completed", "timestamp": datetime.now().isoformat()}

# ============= DAG TASKS =============

# Task Group: Data Preparation
with TaskGroup("01_data_preparation") as data_group:
    check_data_task = PythonOperator(
        task_id='check_data_availability',
        python_callable=check_data_availability,
        retries=1,
        pool='default_pool',
    )

# Task Group: Model Training
with TaskGroup("02_model_training") as training_group:
    train_task = PythonOperator(
        task_id='train_models',
        python_callable=train_models,
        pool='gpu_pool',  # Pool dédié GPU si disponible
    )
    
    validate_task = PythonOperator(
        task_id='validate_models',
        python_callable=validate_models,
    )
    
    train_task >> validate_task

# Task Group: Monitoring & Validation
with TaskGroup("03_monitoring") as monitoring_group:
    health_check_task = PythonOperator(
        task_id='health_check_api',
        python_callable=health_check_api,
        retries=3,
        retry_delay=timedelta(seconds=30),
    )
    
    mlflow_task = PythonOperator(
        task_id='log_mlflow_info',
        python_callable=log_mlflow_experiment,
    )

# Task: Completion notification
complete_task = PythonOperator(
    task_id='notify_completion',
    python_callable=notify_completion,
)

# ============= DAG EXECUTION FLOW =============
data_group >> training_group >> monitoring_group >> complete_task

# ============= Optional: Bash task pour scripts custom =============
# Décommenter si vous avez des scripts shell à exécuter

# cleanup_task = BashOperator(
#     task_id='cleanup_old_logs',
#     bash_command='find /app/logs -mtime +7 -delete',
#     dag=dag,
# )

# ============= DAG Documentation =============
dag.doc_md = """
# 🚀 MLOps Pipeline - ESPRIT_PI E-Commerce

## Vue d'ensemble
Pipeline d'orchestration complète pour le machine learning :
- ✅ Vérification des données
- 🔨 Entraînement des modèles
- 🔍 Validation
- 💚 Monitoring & Health checks
- 📊 Logging MLFlow

## Schedule
- **Fréquence**: Quotidienne à 2h du matin
- **Timezone**: UTC
- **Max active runs**: 1

## Services
- **Data**: 02_ML_Engineering/data/
- **Models**: 02_ML_Engineering/models/
- **MLFlow**: http://localhost:5000
- **API**: http://localhost:8000
- **Airflow**: http://localhost:8080

## Configuration
Voir: `mlops_workshop/config.py`

## Logs
Voir: `mlops_workshop/logs/`
Voir: `E_Commerce__airflow_Orchestration/logs/`
"""
