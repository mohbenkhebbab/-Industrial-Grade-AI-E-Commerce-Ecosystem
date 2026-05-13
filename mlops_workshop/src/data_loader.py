# src/data_loader.py
"""
Data Loader - Charge les données depuis 02_ML_Engineering
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

# Configuration
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    DATA_RAW_PATH,
    DATA_PROCESSED_PATH,
    MODELS_PATH,
    DATA_SAMPLE_SIZE,
    DATA_RANDOM_STATE,
)

logger = logging.getLogger(__name__)


class DataLoader:
    """Charge les données depuis le dossier 02_ML_Engineering"""

    def __init__(self):
        self.raw_path = DATA_RAW_PATH
        self.processed_path = DATA_PROCESSED_PATH
        self.models_path = MODELS_PATH

    def load_raw_data(self, filename: str, sample_size: Optional[int] = None) -> pd.DataFrame:
        """
        Charge les données brutes

        Args:
            filename: Nom du fichier CSV
            sample_size: Nombre de lignes à charger (None = tout)

        Returns:
            DataFrame chargé
        """
        filepath = self.raw_path / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Fichier non trouvé: {filepath}")

        # Charger avec ou sans sample
        nrows = sample_size or DATA_SAMPLE_SIZE
        df = pd.read_csv(filepath, nrows=nrows)

        logger.info(f"✅ Raw data chargées: {filename}")
        logger.info(f"   Shape: {df.shape}")
        logger.info(f"   Colonnes: {list(df.columns)[:5]}... ({len(df.columns)} total)")
        logger.info(f"   Memory: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

        return df

    def load_processed_data(self, filename: str, sample_size: Optional[int] = None) -> pd.DataFrame:
        """
        Charge les données traitées

        Args:
            filename: Nom du fichier CSV
            sample_size: Nombre de lignes à charger (None = tout)

        Returns:
            DataFrame chargé
        """
        filepath = self.processed_path / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Fichier non trouvé: {filepath}")

        nrows = sample_size or DATA_SAMPLE_SIZE
        df = pd.read_csv(filepath, nrows=nrows)

        logger.info(f"✅ Processed data chargées: {filename}")
        logger.info(f"   Shape: {df.shape}")
        logger.info(f"   Memory: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

        return df

    def load_all_raw_data(self) -> Dict[str, pd.DataFrame]:
        """Charge tous les fichiers CSV bruts"""
        data = {}
        files = list(self.raw_path.glob("*.csv"))

        if not files:
            logger.warning(f"Aucun fichier CSV trouvé dans {self.raw_path}")
            return data

        logger.info(f"📊 Chargement de {len(files)} fichiers raw...")
        for filepath in files:
            try:
                df = pd.read_csv(filepath)
                data[filepath.stem] = df
                logger.info(f"  ✅ {filepath.name} ({df.shape})")
            except Exception as e:
                logger.error(f"  ❌ Erreur avec {filepath.name}: {str(e)}")

        return data

    def load_all_processed_data(self) -> Dict[str, pd.DataFrame]:
        """Charge tous les fichiers CSV traités"""
        data = {}
        files = list(self.processed_path.glob("*.csv"))

        if not files:
            logger.warning(f"Aucun fichier CSV trouvé dans {self.processed_path}")
            return data

        logger.info(f"📊 Chargement de {len(files)} fichiers processed...")
        for filepath in files:
            try:
                df = pd.read_csv(filepath)
                data[filepath.stem] = df
                logger.info(f"  ✅ {filepath.name} ({df.shape})")
            except Exception as e:
                logger.error(f"  ❌ Erreur avec {filepath.name}: {str(e)}")

        return data

    def load_all_data(self) -> Dict[str, Dict[str, pd.DataFrame]]:
        """Charge toutes les données disponibles"""
        all_data = {
            "raw": self.load_all_raw_data(),
            "processed": self.load_all_processed_data(),
        }
        
        total = len(all_data["raw"]) + len(all_data["processed"])
        logger.info(f"✅ Total: {total} datasets chargés")
        
        return all_data

    def list_available_files(self) -> Dict[str, List[str]]:
        """Liste les fichiers disponibles"""
        files = {
            "raw": [f.name for f in self.raw_path.glob("*.csv")],
            "processed": [f.name for f in self.processed_path.glob("*.csv")],
        }
        return files

    def get_data_info(self) -> Dict:
        """Retourne les info sur les données"""
        raw_files = list(self.raw_path.glob("*.csv"))
        processed_files = list(self.processed_path.glob("*.csv"))

        info = {
            "raw_path": str(self.raw_path),
            "processed_path": str(self.processed_path),
            "raw_files_count": len(raw_files),
            "processed_files_count": len(processed_files),
            "raw_files": [f.name for f in raw_files],
            "processed_files": [f.name for f in processed_files],
        }

        # Calculer les sizes
        total_raw_size = sum(f.stat().st_size for f in raw_files) / 1024**2
        total_processed_size = sum(f.stat().st_size for f in processed_files) / 1024**2

        info["total_raw_size_mb"] = round(total_raw_size, 2)
        info["total_processed_size_mb"] = round(total_processed_size, 2)

        return info

    def split_data(
        self,
        df: pd.DataFrame,
        test_size: float = 0.2,
        random_state: int = None
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split train/test

        Args:
            df: DataFrame à splitter
            test_size: Proportion du test set
            random_state: Seed pour reproducibilité

        Returns:
            Tuple (X_train, X_test)
        """
        from sklearn.model_selection import train_test_split

        random_state = random_state or DATA_RANDOM_STATE

        train, test = train_test_split(
            df,
            test_size=test_size,
            random_state=random_state
        )

        logger.info(f"✅ Data split: {train.shape[0]} train, {test.shape[0]} test")

        return train, test


# Utilisation exemple
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    loader = DataLoader()

    # 1. Info sur les données
    print("\n📁 === INFORMATION SUR LES DONNÉES ===")
    info = loader.get_data_info()
    import json
    print(json.dumps(info, indent=2, default=str))

    # 2. Lister les fichiers
    print("\n📊 === FICHIERS DISPONIBLES ===")
    files = loader.list_available_files()
    for category, file_list in files.items():
        print(f"\n{category.upper()}:")
        for f in file_list:
            print(f"  - {f}")

    # 3. Charger un fichier spécifique
    print("\n📥 === CHARGER UN FICHIER ===")
    if files["processed"]:
        first_file = files["processed"][0]
        df = loader.load_processed_data(first_file)
        print(f"\nAperçu du {first_file}:")
        print(df.head())
        print(f"\nStatistiques:")
        print(df.describe())
