"""
Configuration de la connexion PostgreSQL et modèles ORM SQLAlchemy
"""
from sqlalchemy import create_engine, Column, Integer, Float, DateTime, String, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging

from config import settings

logger = logging.getLogger(__name__)

# Création du moteur SQLAlchemy
engine = create_engine(
    settings.database_url,
    echo=settings.DEBUG,
    pool_pre_ping=True,  # Teste la connexion avant chaque requête
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class WaterLevelData(Base):
    """
    Modèle pour stocker les niveaux d'eau historiques
    """
    __tablename__ = "water_level_data"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, index=True, nullable=False)
    level_meters = Column(Float, nullable=False)
    flow_rate = Column(Float, nullable=True)  # Débit en m³/s
    rainfall_mm = Column(Float, nullable=True)  # Pluie en mm
    source = Column(String(50), default="hubeaux")  # Source des données
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<WaterLevelData(timestamp={self.timestamp}, level={self.level_meters}m)>"


class PredictionData(Base):
    """
    Modèle pour stocker les prédictions du modèle ML
    """
    __tablename__ = "prediction_data"
    
    id = Column(Integer, primary_key=True, index=True)
    predicted_timestamp = Column(DateTime, index=True, nullable=False)
    predicted_level = Column(Float, nullable=False)
    confidence_interval_lower = Column(Float, nullable=True)
    confidence_interval_upper = Column(Float, nullable=True)
    model_version = Column(String(50), default="1.0")
    prediction_made_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<PredictionData(timestamp={self.predicted_timestamp}, level={self.predicted_level}m)>"


class AlertHistory(Base):
    """
    Modèle pour l'historique des alertes
    """
    __tablename__ = "alert_history"
    
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(50), nullable=False)  # "vigilance", "alert", "info"
    alert_level = Column(Float, nullable=False)  # Niveau d'eau qui a déclenché l'alerte
    message = Column(String(255), nullable=False)
    triggered_at = Column(DateTime, default=datetime.utcnow, index=True)
    resolved_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<AlertHistory(type={self.alert_type}, level={self.alert_level}m)>"


# Créer les tables au démarrage
def init_db():
    """
    Crée toutes les tables si elles n'existent pas
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Base de données initialisée avec succès")
    except Exception as e:
        logger.warning(f"⚠️ Erreur lors de l'initialisation de la base: {e}")
        logger.warning("⚠️ La base de données peut ne pas être accessible. Continuant en mode démo...")
        # Ne pas lever l'exception pour permettre au serveur de démarrer en mode démo
        pass


def get_db():
    """
    Dépendance pour obtenir une session de base de données dans les routes FastAPI
    Usage:
        @app.get("/")
        def read_data(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Event listener pour log les erreurs de connexion
@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    logger.debug(f"✓ Connexion PostgreSQL établie")


@event.listens_for(engine, "close")
def receive_close(dbapi_conn, connection_record):
    logger.debug(f"✓ Connexion PostgreSQL fermée")


if __name__ == "__main__":
    init_db()
    print("✓ Tables créées")
