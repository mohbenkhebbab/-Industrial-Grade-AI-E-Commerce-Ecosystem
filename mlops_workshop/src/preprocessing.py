# src/preprocessing.py
"""
Data Preprocessing Module
"""
import pandas as pd
import numpy as np
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class Preprocessor:
    """Prétraitement des données pour ML"""

    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame,
        strategy: str = "drop",
        threshold: float = 0.5
    ) -> pd.DataFrame:
        """
        Gérer les valeurs manquantes

        Args:
            df: DataFrame
            strategy: "drop" ou "mean" ou "median"
            threshold: Supprimer colonnes avec > threshold% NaN

        Returns:
            DataFrame nettoyé
        """
        initial_shape = df.shape

        # Supprimer colonnes avec trop de NaN
        missing_ratio = df.isnull().sum() / len(df)
        cols_to_drop = missing_ratio[missing_ratio > threshold].index
        df = df.drop(columns=cols_to_drop)

        if len(cols_to_drop) > 0:
            logger.info(f"  Colonnes supprimées (>{threshold*100}% NaN): {list(cols_to_drop)}")

        # Traiter les NaN restantes
        if strategy == "drop":
            df = df.dropna()
        elif strategy == "mean":
            for col in df.select_dtypes(include=[np.number]).columns:
                df[col].fillna(df[col].mean(), inplace=True)
        elif strategy == "median":
            for col in df.select_dtypes(include=[np.number]).columns:
                df[col].fillna(df[col].median(), inplace=True)

        logger.info(f"  Missing values handling: {initial_shape} → {df.shape}")

        return df

    @staticmethod
    def remove_outliers(
        df: pd.DataFrame,
        method: str = "iqr",
        threshold: float = 3.0
    ) -> pd.DataFrame:
        """
        Supprimer les outliers

        Args:
            df: DataFrame
            method: "iqr" ou "zscore"
            threshold: Seuil pour zscore

        Returns:
            DataFrame sans outliers
        """
        initial_rows = len(df)
        numeric_cols = df.select_dtypes(include=[np.number]).columns

        if method == "iqr":
            Q1 = df[numeric_cols].quantile(0.25)
            Q3 = df[numeric_cols].quantile(0.75)
            IQR = Q3 - Q1
            mask = ~((df[numeric_cols] < (Q1 - 1.5 * IQR)) | 
                     (df[numeric_cols] > (Q3 + 1.5 * IQR))).any(axis=1)
            df = df[mask]

        elif method == "zscore":
            from scipy import stats
            z_scores = np.abs(stats.zscore(df[numeric_cols].dropna()))
            mask = (z_scores < threshold).all(axis=1)
            df = df[mask]

        removed = initial_rows - len(df)
        logger.info(f"  Outliers removed ({method}): {removed} rows")

        return df

    @staticmethod
    def feature_scaling(
        df: pd.DataFrame,
        method: str = "standardscaler"
    ) -> Tuple[pd.DataFrame, object]:
        """
        Normaliser les features numériques

        Args:
            df: DataFrame
            method: "standardscaler", "minmax"

        Returns:
            DataFrame normalisé, Scaler object
        """
        from sklearn.preprocessing import StandardScaler, MinMaxScaler

        numeric_cols = df.select_dtypes(include=[np.number]).columns

        if method == "standardscaler":
            scaler = StandardScaler()
        else:
            scaler = MinMaxScaler()

        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        logger.info(f"  Feature scaling applied ({method})")

        return df, scaler

    @staticmethod
    def encode_categorical(df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
        """
        Encoder les variables catégories

        Returns:
            DataFrame encodé, Dictionnaire des encodeurs
        """
        encoders = {}
        categorical_cols = df.select_dtypes(include=['object']).columns

        for col in categorical_cols:
            unique_values = df[col].unique()
            encoder = {val: idx for idx, val in enumerate(unique_values)}
            df[col] = df[col].map(encoder)
            encoders[col] = encoder
            logger.info(f"  Encoded {col}: {len(encoder)} unique values")

        return df, encoders

    @staticmethod
    def feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
        """
        Feature engineering custom

        Args:
            df: DataFrame

        Returns:
            DataFrame avec nouvelles features
        """
        # À adapter selon vos données
        
        # Exemple: Créer des features temporelles si date exists
        date_cols = df.select_dtypes(include=['object']).columns
        for col in date_cols:
            try:
                df[col] = pd.to_datetime(df[col])
                df[f'{col}_year'] = df[col].dt.year
                df[f'{col}_month'] = df[col].dt.month
                df[f'{col}_dayofweek'] = df[col].dt.dayofweek
                logger.info(f"  Created temporal features for {col}")
            except:
                pass

        return df

    @staticmethod
    def prepare_train_data(
        df: pd.DataFrame,
        target_column: str,
        drop_columns: Optional[list] = None
    ) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Préparer X et y pour l'entraînement

        Args:
            df: DataFrame complet
            target_column: Nom de la colonne cible
            drop_columns: Colonnes à supprimer

        Returns:
            Tuple (X, y)
        """
        if target_column not in df.columns:
            raise ValueError(f"Colonne cible '{target_column}' non trouvée")

        X = df.drop(columns=[target_column] + (drop_columns or []))
        y = df[target_column]

        logger.info(f"  X shape: {X.shape}")
        logger.info(f"  y shape: {y.shape}")

        return X, y
