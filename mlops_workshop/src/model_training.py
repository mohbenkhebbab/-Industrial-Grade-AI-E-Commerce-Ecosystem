# src/model_training.py
"""
Model Training Module
"""
import logging
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans
import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature

logger = logging.getLogger(__name__)

class ModelTrainer:
    """Entraîner les modèles ML"""

    @staticmethod
    def train_regression(X_train, y_train, **kwargs):
        """Entraîner un modèle de régression"""
        default_params = {
            'n_estimators': 100,
            'max_depth': 10,
            'random_state': 42,
            'n_jobs': -1
        }
        default_params.update(kwargs)

        logger.info("🔨 Training Regression Model...")
        model = RandomForestRegressor(**default_params)
        model.fit(X_train, y_train)

        # Log to MLflow Registry
        signature = infer_signature(X_train, model.predict(X_train))
        mlflow.sklearn.log_model(model, "regression_model", signature=signature)

        logger.info(f"✅ Regression model trained and logged to MLflow")
        return model

    @staticmethod
    def train_classification(X_train, y_train, **kwargs):
        """Entraîner un modèle de classification"""
        default_params = {
            'n_estimators': 100,
            'max_depth': 10,
            'random_state': 42,
            'n_jobs': -1
        }
        default_params.update(kwargs)

        logger.info("🔨 Training Classification Model...")
        model = RandomForestClassifier(**default_params)
        model.fit(X_train, y_train)

        logger.info(f"✅ Classification model trained")
        return model

    @staticmethod
    def train_clustering(X_train, n_clusters=3, **kwargs):
        """Entraîner un modèle de clustering"""
        default_params = {
            'n_clusters': n_clusters,
            'random_state': 42,
            'n_init': 10
        }
        default_params.update(kwargs)

        logger.info("🔨 Training Clustering Model...")
        model = KMeans(**default_params)
        model.fit(X_train)

        logger.info(f"✅ Clustering model trained ({n_clusters} clusters)")
        return model

    @staticmethod
    def save_model(model, filepath):
        """Sauvegarder le modèle"""
        joblib.dump(model, filepath)
        logger.info(f"✅ Model saved: {filepath}")

    @staticmethod
    def load_model(filepath):
        """Charger un modèle"""
        model = joblib.load(filepath)
        logger.info(f"✅ Model loaded: {filepath}")
        return model
