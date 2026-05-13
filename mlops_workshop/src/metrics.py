# src/metrics.py
"""
Model Evaluation & Metrics
"""
import logging
from sklearn.metrics import (
    mean_squared_error,
    r2_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)
import numpy as np

logger = logging.getLogger(__name__)


class MetricsCalculator:
    """Calculer les métriques de performance"""

    @staticmethod
    def evaluate_regression(y_true, y_pred):
        """Évaluer un modèle de régression"""
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_true, y_pred)
        mae = np.mean(np.abs(y_true - y_pred))

        metrics = {
            'mse': float(mse),
            'rmse': float(rmse),
            'r2': float(r2),
            'mae': float(mae)
        }

        logger.info(f"📊 Regression Metrics:")
        for k, v in metrics.items():
            logger.info(f"   {k}: {v:.4f}")

        return metrics

    @staticmethod
    def evaluate_classification(y_true, y_pred):
        """Évaluer un modèle de classification"""
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)

        metrics = {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1': float(f1)
        }

        logger.info(f"📊 Classification Metrics:")
        for k, v in metrics.items():
            logger.info(f"   {k}: {v:.4f}")

        return metrics

    @staticmethod
    def evaluate_model(model, X_test, y_test):
        """
        Évaluer un modèle (regression ou classification)

        Returns: Dictionnaire de métriques
        """
        y_pred = model.predict(X_test)

        # Déterminer le type de modèle
        if hasattr(model, '_estimator_type'):
            if model._estimator_type == 'regressor':
                return MetricsCalculator.evaluate_regression(y_test, y_pred)
            elif model._estimator_type == 'classifier':
                return MetricsCalculator.evaluate_classification(y_test, y_pred)

        # Fallback
        return {
            'predictions_count': len(y_pred),
            'test_samples': len(y_test)
        }
