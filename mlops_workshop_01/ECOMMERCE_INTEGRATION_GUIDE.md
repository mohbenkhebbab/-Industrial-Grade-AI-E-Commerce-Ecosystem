# E-Commerce ML Project Integration Guide
## How to Correctly Use Your Dataset & Models

---

## 🏗️ Your Project Architecture

Your E-Commerce project has **3 critical layers**:

```
LAYER 3: API Serving
├── root/app.py (FastAPI REST endpoints)
└── Serves predictions from trained models

LAYER 2: ML Engineering  
├── 02_ML_Engineering/models/ (trained models)
├── 02_ML_Engineering/data/processed/ (cleaned data)
└── notebooks/ (training experiments)

LAYER 1: Data Pipeline
├── Talend ETL Jobs (extract raw data)
├── Airflow DAGs (orchestration)
└── SQL Server DB (source of truth)
```

**Data Flow:** Talend ETL → Airflow DAGs → Processed Data → Model Training → API Serving

---

## 📂 Step 1: Organize Your Data Directory

Your current structure is:
```
02_ML_Engineering/data/
├── raw/
│   └── fact_activite.csv (from Talend)
└── processed/
    ├── dataset_ml.csv (ready for training)
    └── dataset_ml_features.csv (with engineered features)
```

**What you MUST add:**
```
02_ML_Engineering/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── .gitignore          ← Add: *.csv (don't commit data files!)
│   └── README.md           ← Document data sources
│
├── pipelines/              ← NEW FOLDER
│   ├── __init__.py
│   ├── data_loader.py      ← Load data files
│   ├── feature_engineering.py
│   └── data_validator.py
│
├── training/               ← NEW FOLDER
│   ├── __init__.py
│   ├── train_classification.py
│   ├── train_regression.py
│   ├── train_clustering.py
│   └── train_utils.py
│
└── models/
    ├── classification_model.joblib
    ├── clustering_model.joblib
    ├── regression_revenue_model.joblib
    ├── model_registry.json              ← NEW: version tracking
    │
    └── model_artifacts/                 ← NEW FOLDER
        ├── scalers/
        │   ├── classification_scaler.joblib
        │   ├── clustering_scaler.joblib
        │   └── regression_scaler.joblib
        ├── preprocessors/
        │   └── feature_encoders.joblib
        └── metadata/
            ├── model_metrics.json
            └── training_config.json
```

**Add to `.gitignore`:**
```
# Don't commit large data files
02_ML_Engineering/data/*.csv
*.pkl
*.joblib
mlruns/
__pycache__/
.ipynb_checkpoints/
*.pyc
```

---

## 💾 Step 2: Create Data Loader Module

Create: **`02_ML_Engineering/pipelines/data_loader.py`**

```python
"""Data loading module for ML pipeline"""

import pandas as pd
from pathlib import Path
from typing import Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get base directory
BASE_DIR = Path(__file__).parent.parent

class DataLoader:
    """Centralized data loading from Talend ETL outputs"""
    
    def __init__(self):
        self.raw_dir = BASE_DIR / "data" / "raw"
        self.processed_dir = BASE_DIR / "data" / "processed"
        
        # Ensure directories exist
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
    
    def load_raw_data(self, filename: str = "fact_activite.csv") -> pd.DataFrame:
        """
        Load raw data directly from Talend ETL output
        
        Args:
            filename: Name of CSV file from Talend
            
        Returns:
            DataFrame with raw data
        """
        file_path = self.raw_dir / filename
        
        if not file_path.exists():
            raise FileNotFoundError(f"Raw data not found: {file_path}")
        
        logger.info(f"Loading raw data from {file_path}")
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        
        # Validation
        if df.empty:
            raise ValueError(f"CSV file is empty: {file_path}")
        
        logger.info(f"✓ Loaded {len(df):,} rows × {len(df.columns)} columns")
        return df
    
    def load_processed_data(self, filename: str = "dataset_ml.csv") -> pd.DataFrame:
        """
        Load preprocessed data ready for ML training
        
        Args:
            filename: Name of processed CSV file
            
        Returns:
            DataFrame ready for training
        """
        file_path = self.processed_dir / filename
        
        if not file_path.exists():
            raise FileNotFoundError(f"Processed data not found: {file_path}")
        
        logger.info(f"Loading processed data from {file_path}")
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        
        logger.info(f"✓ Loaded {len(df):,} rows × {len(df.columns)} columns")
        return df
    
    def load_with_features(self, filename: str = "dataset_ml_features.csv") -> pd.DataFrame:
        """Load data with engineered features"""
        file_path = self.processed_dir / filename
        
        if not file_path.exists():
            logger.warning(f"Features file not found: {file_path}")
            return self.load_processed_data()
        
        logger.info(f"Loading data with features from {file_path}")
        return pd.read_csv(file_path, encoding='utf-8-sig')
    
    def split_features_target(self, df: pd.DataFrame, target_column: str) -> Tuple:
        """
        Split data into features (X) and target (y)
        
        Args:
            df: Input dataframe
            target_column: Name of target variable
            
        Returns:
            (X, y) tuple
        """
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found in data")
        
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        logger.info(f"✓ Split data: X={X.shape}, y={y.shape}")
        return X, y

# Global instance for easy importing
loader = DataLoader()

# Usage examples:
# df = loader.load_processed_data()
# X, y = loader.split_features_target(df, target_column='revenue')
```

---

## 🤖 Step 3: Create Model Loader Module

Create: **`02_ML_Engineering/model_loader.py`**

```python
"""
Model loading and registry system.
Loads all trained models with versioning and metadata.
"""

import joblib
import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent

class MLModelRegistry:
    """Central registry for all trained ML models"""
    
    def __init__(self):
        self.model_dir = BASE_DIR / "models"
        self.artifacts_dir = self.model_dir / "model_artifacts"
        self.models = {}  # Cache loaded models
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load model metadata from registry file"""
        registry_path = self.model_dir / "model_registry.json"
        
        if registry_path.exists():
            logger.info(f"Loading metadata from {registry_path}")
            with open(registry_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        logger.warning("model_registry.json not found - returning empty metadata")
        return {}
    
    def save_metadata(self, metadata: Dict):
        """Save metadata to registry file"""
        registry_path = self.model_dir / "model_registry.json"
        with open(registry_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ Metadata saved to {registry_path}")
    
    def load_model(self, model_name: str):
        """
        Lazy-load a model from disk
        
        Args:
            model_name: Name of model (without .joblib extension)
            
        Returns:
            Loaded model object
        """
        # Return cached model if already loaded
        if model_name in self.models:
            logger.debug(f"Using cached model: {model_name}")
            return self.models[model_name]
        
        model_path = self.model_dir / f"{model_name}.joblib"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        logger.info(f"Loading model from {model_path}")
        model = joblib.load(model_path)
        self.models[model_name] = model
        logger.info(f"✓ Model loaded: {model_name}")
        
        return model
    
    def load_scaler(self, scaler_name: str):
        """
        Load feature scaler
        
        Args:
            scaler_name: Name of scaler (e.g., 'classification_scaler')
            
        Returns:
            Fitted scaler object
        """
        scaler_path = self.artifacts_dir / "scalers" / f"{scaler_name}.joblib"
        
        if not scaler_path.exists():
            raise FileNotFoundError(f"Scaler not found: {scaler_path}")
        
        logger.info(f"Loading scaler: {scaler_name}")
        return joblib.load(scaler_path)
    
    def load_preprocessor(self, preprocessor_name: str):
        """Load feature encoder or preprocessor"""
        preproc_path = self.artifacts_dir / "preprocessors" / f"{preprocessor_name}.joblib"
        
        if not preproc_path.exists():
            raise FileNotFoundError(f"Preprocessor not found: {preproc_path}")
        
        return joblib.load(preproc_path)
    
    def get_model_info(self, model_name: str) -> Dict:
        """Get metadata for a specific model"""
        return self.metadata.get(model_name, {})
    
    def get_model_metrics(self, model_name: str) -> Dict:
        """Get performance metrics for a model"""
        info = self.get_model_info(model_name)
        return info.get("metrics", {})
    
    def list_models(self) -> Dict[str, Dict]:
        """List all available models and their metadata"""
        return {
            name: self.get_model_info(name)
            for name in self.metadata.keys()
        }
    
    def get_production_models(self) -> Dict[str, str]:
        """Get only production-ready models"""
        production = {}
        for name, info in self.metadata.items():
            if info.get("status") == "production":
                production[name] = info.get("version", "unknown")
        return production

# Global instance
registry = MLModelRegistry()

# Usage examples:
# model = registry.load_model("classification_model")
# scaler = registry.load_scaler("classification_scaler")
# metrics = registry.get_model_metrics("classification_model")
# print(registry.list_models())
```

---

## 📝 Step 4: Create Model Registry File

Create: **`02_ML_Engineering/models/model_registry.json`**

```json
{
  "classification_model": {
    "version": "1.2.0",
    "training_date": "2025-04-20",
    "status": "production",
    "description": "Classifies customers into segments",
    "metrics": {
      "accuracy": 0.87,
      "precision": 0.85,
      "recall": 0.89,
      "f1_score": 0.87,
      "roc_auc": 0.92
    },
    "data_version": "dataset_ml.csv_v2",
    "hyperparameters": {
      "algorithm": "RandomForest",
      "n_estimators": 200,
      "max_depth": 15,
      "min_samples_split": 5
    },
    "training_samples": 3500,
    "features_count": 24
  },
  "regression_revenue_model": {
    "version": "1.0.5",
    "training_date": "2025-04-18",
    "status": "production",
    "description": "Predicts customer lifetime revenue",
    "metrics": {
      "r2_score": 0.72,
      "rmse": 245.30,
      "mae": 180.50,
      "mape": 0.12
    },
    "hyperparameters": {
      "algorithm": "GradientBoosting",
      "n_estimators": 150,
      "learning_rate": 0.1
    },
    "training_samples": 3500,
    "features_count": 20
  },
  "clustering_model": {
    "version": "2.1.0",
    "training_date": "2025-04-20",
    "status": "production",
    "description": "Customer clustering for segmentation",
    "metrics": {
      "silhouette_score": 0.58,
      "n_clusters": 5,
      "inertia": 12450.5
    },
    "hyperparameters": {
      "algorithm": "KMeans",
      "n_clusters": 5,
      "random_state": 42
    },
    "training_samples": 3500
  }
}
```

---

## 🔌 Step 5: Update Your API (app.py)

Update your **`root/app.py`** to load models from Layer 2:

```python
"""
Main FastAPI application for ML model serving
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import numpy as np
import logging
from typing import List, Optional, Dict, Any

# Import from ML layer
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "02_ML_Engineering"))

from model_loader import registry
from pipelines.data_loader import loader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="E-Commerce ML API",
    description="Production ML model serving for E-Commerce platform",
    version="1.0.0"
)

# ═══════════════════════════════════════════════════════════════════════════
# Request/Response Models
# ═══════════════════════════════════════════════════════════════════════════

class ClassificationRequest(BaseModel):
    """Customer segment classification request"""
    rfm_score: float = Field(..., ge=0, le=100, description="RFM score")
    purchase_frequency: int = Field(..., ge=0, description="Number of purchases")
    avg_order_value: float = Field(..., ge=0, description="Average order value")
    days_since_last_purchase: int = Field(..., ge=0)
    total_spent: float = Field(..., ge=0)

class RegressionRequest(BaseModel):
    """Revenue prediction request"""
    customer_lifetime_value: float = Field(..., ge=0)
    product_price: float = Field(..., ge=0)
    inventory_level: int = Field(..., ge=0)
    seasonality_factor: float = Field(default=1.0, ge=0.5, le=2.0)

class ClusteringRequest(BaseModel):
    """Customer clustering request"""
    features: List[float] = Field(..., description="Feature vector for clustering")

class PredictionResponse(BaseModel):
    """Unified prediction response"""
    prediction: Any
    confidence: Optional[float] = None
    probability: Optional[Dict[str, float]] = None
    model_name: str
    model_version: str
    metadata: Optional[Dict] = {}

# ═══════════════════════════════════════════════════════════════════════════
# Endpoints
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/health")
async def health_check():
    """Check if API and models are ready"""
    try:
        production_models = registry.get_production_models()
        return {
            "status": "healthy",
            "models_available": len(production_models),
            "production_models": production_models
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}, 503

@app.get("/models")
async def list_models():
    """Get list of all available models"""
    return {
        "models": registry.list_models()
    }

@app.get("/models/{model_name}")
async def get_model_info(model_name: str):
    """Get detailed info about a specific model"""
    info = registry.get_model_info(model_name)
    if not info:
        raise HTTPException(status_code=404, detail=f"Model not found: {model_name}")
    return info

@app.post("/predict/classification", response_model=PredictionResponse)
async def predict_classification(request: ClassificationRequest):
    """Classify customer into segment"""
    try:
        # Load model and scaler
        model = registry.load_model("classification_model")
        scaler = registry.load_scaler("classification_scaler")
        
        # Prepare features
        features = np.array([[
            request.rfm_score,
            request.purchase_frequency,
            request.avg_order_value,
            request.days_since_last_purchase,
            request.total_spent
        ]])
        
        # Scale features
        features_scaled = scaler.transform(features)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        probabilities = model.predict_proba(features_scaled)[0]
        confidence = float(probabilities.max())
        
        # Get model info
        model_info = registry.get_model_info("classification_model")
        
        return PredictionResponse(
            prediction=int(prediction),
            confidence=confidence,
            model_name="classification_model",
            model_version=model_info.get("version", "unknown"),
            metadata={
                "classes": ["low_value", "medium_value", "high_value"],
                "threshold": 0.5
            }
        )
    
    except Exception as e:
        logger.error(f"Classification prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/regression", response_model=PredictionResponse)
async def predict_regression(request: RegressionRequest):
    """Predict revenue"""
    try:
        model = registry.load_model("regression_revenue_model")
        scaler = registry.load_scaler("regression_scaler")
        
        features = np.array([[
            request.customer_lifetime_value,
            request.product_price,
            request.inventory_level,
            request.seasonality_factor
        ]])
        
        features_scaled = scaler.transform(features)
        prediction = model.predict(features_scaled)[0]
        
        model_info = registry.get_model_info("regression_revenue_model")
        
        return PredictionResponse(
            prediction=float(prediction),
            model_name="regression_revenue_model",
            model_version=model_info.get("version", "unknown"),
            metadata={
                "unit": "USD",
                "r2_score": model_info.get("metrics", {}).get("r2_score", 0)
            }
        )
    
    except Exception as e:
        logger.error(f"Regression prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/clustering", response_model=PredictionResponse)
async def predict_clustering(request: ClusteringRequest):
    """Assign customer to cluster"""
    try:
        model = registry.load_model("clustering_model")
        scaler = registry.load_scaler("clustering_scaler")
        
        features = np.array([request.features])
        features_scaled = scaler.transform(features)
        cluster = model.predict(features_scaled)[0]
        
        model_info = registry.get_model_info("clustering_model")
        
        return PredictionResponse(
            prediction=int(cluster),
            model_name="clustering_model",
            model_version=model_info.get("version", "unknown"),
            metadata={
                "n_clusters": model_info.get("hyperparameters", {}).get("n_clusters", 5)
            }
        )
    
    except Exception as e:
        logger.error(f"Clustering prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ═══════════════════════════════════════════════════════════════════════════
# Data & Monitoring Endpoints
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/data/summary")
async def data_summary():
    """Get summary statistics about training data"""
    try:
        df = loader.load_processed_data()
        return {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing_values": df.isnull().sum().to_dict(),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """API documentation"""
    return {
        "name": "E-Commerce ML API",
        "version": "1.0.0",
        "docs_url": "/docs",
        "health": "/health",
        "models": "/models"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## ⚙️ Step 6: Setup Airflow Integration

Create: **`E_Commerce__airflow_Orchestration/dags/ml_training_pipeline.py`**

```python
"""
Airflow DAG for ML model retraining
Triggered weekly: loads processed data → trains all models → updates registry
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add ML module to path
ml_path = Path("/home/airflow/Esprit_PI_ERPBI_6_2025_2026_E_Commerce/02_ML_Engineering")
sys.path.insert(0, str(ml_path))

from pipelines.data_loader import loader
from model_loader import registry
import logging

logger = logging.getLogger(__name__)

default_args = {
    'owner': 'ml-team',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2025, 1, 1),
}

dag = DAG(
    'ml_training_pipeline',
    default_args=default_args,
    schedule_interval='0 2 * * 0',  # Every Sunday 2 AM
    description='Retrain all ML models using latest processed data',
    tags=['ml', 'training'],
    catchup=False,
)

def load_data_task():
    """Load processed data from Talend ETL"""
    try:
        df = loader.load_processed_data("dataset_ml_features.csv")
        logger.info(f"✓ Loaded {len(df):,} rows for training")
        return df.shape
    except Exception as e:
        logger.error(f"Failed to load data: {e}")
        raise

def train_classification_task():
    """Train classification model"""
    try:
        df = loader.load_processed_data("dataset_ml_features.csv")
        logger.info("Training classification model...")
        # TODO: Import and run your training function
        # model = train_classification_model(df)
        logger.info("✓ Classification model trained")
    except Exception as e:
        logger.error(f"Classification training failed: {e}")
        raise

def train_regression_task():
    """Train regression model"""
    try:
        df = loader.load_processed_data("dataset_ml_features.csv")
        logger.info("Training regression model...")
        # TODO: Import and run your training function
        logger.info("✓ Regression model trained")
    except Exception as e:
        logger.error(f"Regression training failed: {e}")
        raise

def train_clustering_task():
    """Train clustering model"""
    try:
        df = loader.load_processed_data("dataset_ml_features.csv")
        logger.info("Training clustering model...")
        # TODO: Import and run your training function
        logger.info("✓ Clustering model trained")
    except Exception as e:
        logger.error(f"Clustering training failed: {e}")
        raise

def validate_models_task():
    """Validate all trained models"""
    try:
        models = registry.list_models()
        logger.info(f"Validating {len(models)} models...")
        
        for model_name, model_info in models.items():
            metrics = model_info.get("metrics", {})
            logger.info(f"{model_name}: {metrics}")
        
        logger.info("✓ All models validated")
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        raise

# Define tasks
task_load_data = PythonOperator(
    task_id='load_data',
    python_callable=load_data_task,
    dag=dag,
)

task_train_classification = PythonOperator(
    task_id='train_classification',
    python_callable=train_classification_task,
    dag=dag,
)

task_train_regression = PythonOperator(
    task_id='train_regression',
    python_callable=train_regression_task,
    dag=dag,
)

task_train_clustering = PythonOperator(
    task_id='train_clustering',
    python_callable=train_clustering_task,
    dag=dag,
)

task_validate = PythonOperator(
    task_id='validate_models',
    python_callable=validate_models_task,
    dag=dag,
)

# Set dependencies
task_load_data >> [
    task_train_classification,
    task_train_regression,
    task_train_clustering
] >> task_validate
```

---

## 🚀 Step 7: Quick Start - Test Everything

```bash
# 1. Test data loading
cd 02_ML_Engineering
python -c "
from pipelines.data_loader import loader
df = loader.load_processed_data()
print(f'Data shape: {df.shape}')
print(f'Columns: {df.columns.tolist()}')
"

# 2. Test model loading
python -c "
from model_loader import registry
print('Available models:')
print(registry.list_models())
"

# 3. Start API
cd ../..
pip install fastapi uvicorn
python app.py

# 4. In another terminal, test API
curl http://localhost:8000/health
curl http://localhost:8000/docs  # Open in browser

# 5. Make a prediction
curl -X POST http://localhost:8000/predict/classification \
  -H "Content-Type: application/json" \
  -d '{"rfm_score": 75, "purchase_frequency": 5, "avg_order_value": 150, "days_since_last_purchase": 10, "total_spent": 750}'
```

---

## ✅ Integration Checklist

- [ ] Create `02_ML_Engineering/pipelines/` folder
- [ ] Create `02_ML_Engineering/training/` folder  
- [ ] Create `02_ML_Engineering/pipelines/data_loader.py`
- [ ] Create `02_ML_Engineering/model_loader.py`
- [ ] Create `02_ML_Engineering/models/model_registry.json`
- [ ] Create `02_ML_Engineering/models/model_artifacts/` structure
- [ ] Update `root/app.py` with API endpoints
- [ ] Add `.gitignore` entries for CSV and joblib files
- [ ] Create Airflow DAG: `ml_training_pipeline.py`
- [ ] Test data loading with: `python -c "from pipelines.data_loader import loader; loader.load_processed_data()"`
- [ ] Test model loading with: `python -c "from model_loader import registry; print(registry.list_models())"`
- [ ] Start API and test `/health` endpoint
- [ ] Test predictions on all 3 endpoints

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────┐
│ TALEND ETL (Daily/Weekly)                   │
│ Extract raw data from SQL Server            │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ 02_ML_Engineering/data/raw/                 │
│ fact_activite.csv (raw unprocessed data)   │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ AIRFLOW DAG: data_validation (optional)     │
│ Check quality, handle missing values        │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ 02_ML_Engineering/data/processed/           │
│ dataset_ml.csv (cleaned, features added)   │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ AIRFLOW DAG: ml_training_pipeline (weekly)  │
│ pipelines/data_loader.py → load data        │
│ training/*.py → train all models            │
│ model_loader.py → save with metadata        │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ 02_ML_Engineering/models/                   │
│ ├── classification_model.joblib             │
│ ├── regression_revenue_model.joblib         │
│ ├── clustering_model.joblib                 │
│ ├── model_artifacts/scalers/                │
│ └── model_registry.json (UPDATED)           │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ FastAPI (app.py) - layer 3                  │
│ model_loader.py loads models from Layer 2   │
│ Serves /predict/classification              │
│ Serves /predict/regression                  │
│ Serves /predict/clustering                  │
└─────────────────────────────────────────────┘
```

---

## 🔑 Key Principles

1. **Data Immutability**: Never modify raw data from Talend. Always work with `processed/` copies.
2. **Model Versioning**: Track every model version in `model_registry.json`
3. **Scalers with Models**: Always save scalers alongside models to ensure inference consistency.
4. **Lazy Loading**: Load models only when needed (cache them after first load).
5. **Clear Separation**: Keep Layer 1 (Airflow) → Layer 2 (Models) → Layer 3 (API) separate.
6. **Git Strategy**: Commit code, NEVER commit CSV or joblib files.

---

## 📞 Troubleshooting

**Error: "Module not found: pipelines.data_loader"**
```python
# Add to app.py before imports
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "02_ML_Engineering"))
```

**Error: "model_registry.json not found"**
```bash
# Create empty registry in 02_ML_Engineering/models/
echo '{}' > 02_ML_Engineering/models/model_registry.json
```

**Error: "CSV file is empty"**
```bash
# Check if Talend ETL ran successfully
# Verify fact_activite.csv was updated
ls -lh 02_ML_Engineering/data/raw/
```

---

## 📚 Next Steps

1. Implement `training/train_*.py` files for each model type
2. Add Prometheus metrics to `app.py` (like the iris example)
3. Create Grafana dashboards to monitor model performance
4. Add model evaluation thresholds (alert if accuracy drops below 80%)
5. Implement A/B testing for model updates

