import logging
from datetime import datetime
from pathlib import Path
import joblib
import mlflow

from config import (
    DATA_PROCESSED_PATH,
    MLOPS_MODELS,
    MLOPS_LOGS,
    MLFLOW_TRACKING_URI,
    MLFLOW_EXPERIMENT_NAME,
    ENV,
    TRAIN_TEST_SPLIT,
    RANDOM_STATE,
)

# Ensure src package is importable
import sys
sys.path.insert(0, str(Path(__file__).parent))

from src.data_loader import DataLoader
from src.preprocessing import Preprocessor
from src.model_training import ModelTrainer
from src.metrics import MetricsCalculator

# Logging
MLOPS_LOGS.mkdir(exist_ok=True, parents=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(MLOPS_LOGS / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("mlops.main")

# MLFlow
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
mlflow.set_experiment(MLFLOW_EXPERIMENT_NAME)


class MLOpsTrainer:
    def __init__(self):
        self.loader = DataLoader()
        self.preprocessor = Preprocessor()
        self.trainer = ModelTrainer()
        self.metrics = MetricsCalculator()

    def load_training_data(self):
        # Default dataset name used in the project
        fname = "dataset_ml_features.csv"
        logger.info(f"Loading processed dataset: {fname}")
        df = self.loader.load_processed_data(fname)
        return df

    def preprocess(self, df):
        logger.info("Preprocessing data...")
        df = self.preprocessor.handle_missing_values(df, strategy="mean")
        df = self.preprocessor.remove_outliers(df, method="iqr")
        df = self.preprocessor.feature_engineering(df)
        return df

    def train_models(self, X_train, y_train, X_test, y_test, run_name: str):
        models = {}
        with mlflow.start_run(run_name=run_name):
            mlflow.log_param("env", ENV)
            mlflow.log_param("train_size", X_train.shape)

            # Regression
            reg = self.trainer.train_regression(X_train, y_train)
            models["regression"] = reg
            reg_metrics = self.metrics.evaluate_model(reg, X_test, y_test)
            for k, v in reg_metrics.items():
                mlflow.log_metric(f"regression_{k}", v)

            # Classification - only if target is categorical
            try:
                clf = self.trainer.train_classification(X_train, y_train)
                models["classification"] = clf
                clf_metrics = self.metrics.evaluate_model(clf, X_test, y_test)
                for k, v in clf_metrics.items():
                    mlflow.log_metric(f"classification_{k}", v)
            except Exception:
                logger.info("Skipping classification training (target may be continuous)")

            # Save artifacts
            MLOPS_MODELS.mkdir(exist_ok=True, parents=True)
            for name, model in models.items():
                path = MLOPS_MODELS / f"{name}_model.joblib"
                joblib.dump(model, path)
                mlflow.log_artifact(str(path))
                logger.info(f"Saved model {name} -> {path}")

        return models

    def run_pipeline(self):
        logger.info("Starting MLOps pipeline")
        df = self.load_training_data()
        df = self.preprocess(df)

        # Expect a target column named `log_Montant_TTC`
        target = "log_Montant_TTC"
        if target not in df.columns:
            logger.warning(f"Column '{target}' not found. Falling back to first available numeric column.")
            # Fallback or error
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                target = numeric_cols[-1] # heuristic
            else:
                raise ValueError("No numeric columns found for target.")

        X = df.drop(columns=[target])
        y = df[target]

        # Split
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TRAIN_TEST_SPLIT, random_state=RANDOM_STATE
        )

        run_name = f"esprit_pi_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        models = self.train_models(X_train, y_train, X_test, y_test, run_name=run_name)

        logger.info("Pipeline finished")
        return models


if __name__ == "__main__":
    trainer = MLOpsTrainer()
    trainer.run_pipeline()
