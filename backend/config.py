"""
Configuration centralisée de l'application AIAFS Monitor
"""
import os
from functools import lru_cache


class Settings:
    """
    Configuration générale de l'application
    À charger depuis variables d'environnement ou fichier .env
    """
    
    def __init__(self):
        # Base de données PostgreSQL
        self.DB_HOST = os.getenv("DB_HOST", "localhost")
        self.DB_PORT = int(os.getenv("DB_PORT", "5432"))
        self.DB_NAME = os.getenv("DB_NAME", "aiafs_db")
        self.DB_USER = os.getenv("DB_USER", "postgres")
        self.DB_PASSWORD = os.getenv("DB_PASSWORD", "wahhab")
        
        # FastAPI
        self.API_TITLE = "AIAFS Monitor API"
        self.API_VERSION = "1.0.0"
        self.API_DESCRIPTION = "API de prévision des crues sur la Liane"
        self.DEBUG = os.getenv("DEBUG", "true").lower() == "true"
        
        # CORS
        self.CORS_ORIGINS = ["http://localhost:3000", "http://localhost:8000"]
        
        # Localisation (Liane)
        self.MAP_CENTER_LAT = 50.7394
        self.MAP_CENTER_LNG = 1.6104
        self.MAP_ZOOM = 10
        self.STATION_NAME = "Liane à Boulogne-sur-Mer"
        
        # Seuils de crue (en mètres)
        self.THRESHOLD_NORMAL = 2.0      # < 2m = Normal
        self.THRESHOLD_VIGILANCE = 3.0   # 2-3m = Vigilance
        self.THRESHOLD_ALERT = 3.8       # > 3.8m = Alerte
        
        # Prédiction ML
        self.MODEL_PATH = "ml/models/random_forest_model.pkl"
        self.PREDICTION_HORIZON = 5      # Horizon de prédiction en heures
        
        # Données
        self.HISTORICAL_DATA_HOURS = 24  # Heures de données historiques à charger
    
    @property
    def database_url(self) -> str:
        """Construit l'URL de connexion PostgreSQL"""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    @property
    def map_center(self) -> dict:
        """Retourne le centre de la carte"""
        return {
            "lat": self.MAP_CENTER_LAT,
            "lng": self.MAP_CENTER_LNG,
            "zoom": self.MAP_ZOOM
        }


# Singleton pour faciliter l'accès
settings = Settings()
