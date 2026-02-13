"""
Routes API pour les prédictions ML
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
import logging

from database import get_db, WaterLevelData, PredictionData
from schemas import PredictionResponse, PredictionsResponse
from ml.predictor import get_predictor
from utils.data_processor import (
    DataProcessor, 
    get_status_level,
    get_status_color
)
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/predictions", tags=["Predictions"])


def get_features_from_history(db: Session) -> dict:
    """
    Construit l'objet features à partir de l'historique de la base de données
    """
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    
    history = db.query(WaterLevelData).filter(
        WaterLevelData.timestamp >= cutoff_time
    ).order_by(WaterLevelData.timestamp).all()
    
    if not history:
        return {
            'current_level': 1.5,
            'mean_level_24h': 1.5,
            'max_level_24h': 1.5,
            'min_level_24h': 1.5,
            'std_level_24h': 0.0,
        }
    
    levels = [h.level_meters for h in history]
    flows = [h.flow_rate for h in history if h.flow_rate is not None]
    rainfall = [h.rainfall_mm for h in history if h.rainfall_mm is not None]
    
    features = DataProcessor.prepare_features_for_ml(
        level_history=levels,
        flow_history=flows if flows else None,
        rainfall_history=rainfall if rainfall else None
    )
    
    return features


@router.get("/5hours", response_model=PredictionsResponse)
def predict_5_hours(db: Session = Depends(get_db)):
    """
    Prédit les 5 prochaines heures avec prédictions récursives
    
    Returns:
        Prédictions pour les 5 prochaines heures
    """
    try:
        # Récupérer les données actuelles
        current = db.query(WaterLevelData).order_by(
            WaterLevelData.timestamp.desc()
        ).first()
        
        if not current:
            raise HTTPException(status_code=404, detail="Aucune donnée disponible")
        
        # Obtenir l'historique
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        history = db.query(WaterLevelData).filter(
            WaterLevelData.timestamp >= cutoff_time
        ).order_by(WaterLevelData.timestamp).all()
        
        current_level = current.level_meters
        
        # Préparer les features
        features = get_features_from_history(db)
        features_history = [{'current_level': h.level_meters} for h in history]
        
        # Faire les prédictions
        predictor = get_predictor(settings.MODEL_PATH)
        predictions = predictor.predict_5_hours_recursive(
            current_level,
            features_history
        )
        
        # Convertir en réponse
        prediction_responses = []
        for i, (timestamp, level) in enumerate(predictions):
            pred_response = PredictionResponse(
                predicted_timestamp=timestamp,
                predicted_level=round(level, 2),
                confidence_interval_lower=round(level - 0.2, 2),
                confidence_interval_upper=round(level + 0.2, 2),
                model_version="1.0"
            )
            prediction_responses.append(pred_response)
            
            # Sauvegarder la prédiction en base
            db_prediction = PredictionData(
                predicted_timestamp=timestamp,
                predicted_level=level,
                confidence_interval_lower=level - 0.2,
                confidence_interval_upper=level + 0.2
            )
            db.add(db_prediction)
        
        db.commit()
        
        # Déterminer la tendance
        levels_list = [p.predicted_level for p in prediction_responses]
        trend_direction, _ = DataProcessor.calculate_trend([current_level] + levels_list)
        
        # Estimer le pic
        peak_hour = DataProcessor.estimate_peak_time(
            current_level,
            levels_list,
            settings.THRESHOLD_ALERT
        )
        
        return {
            "current_level": round(current_level, 2),
            "last_updated": current.timestamp,
            "predictions": prediction_responses,
            "trend": trend_direction,
            "estimated_peak_hour": peak_hour
        }
    
    except Exception as e:
        logger.error(f"Erreur prédiction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/next-hour")
def predict_next_hour(db: Session = Depends(get_db)):
    """
    Prédit le niveau d'eau pour la prochaine heure (T+1h)
    
    Returns:
        Prédiction pour T+1h
    """
    try:
        current = db.query(WaterLevelData).order_by(
            WaterLevelData.timestamp.desc()
        ).first()
        
        if not current:
            raise HTTPException(status_code=404, detail="Aucune donnée disponible")
        
        features = get_features_from_history(db)
        predictor = get_predictor(settings.MODEL_PATH)
        
        predicted_level = predictor.predict_next_hour(features)
        confidence = predictor.get_prediction_confidence(features)
        
        next_hour = datetime.utcnow() + timedelta(hours=1)
        
        # Sauvegarder la prédiction
        db_prediction = PredictionData(
            predicted_timestamp=next_hour,
            predicted_level=predicted_level
        )
        db.add(db_prediction)
        db.commit()
        
        return {
            "current_level": round(current.level_meters, 2),
            "predicted_level": round(predicted_level, 2),
            "predicted_timestamp": next_hour,
            "confidence": confidence,
            "change": round(predicted_level - current.level_meters, 3),
            "last_updated": datetime.utcnow()
        }
    
    except Exception as e:
        logger.error(f"Erreur prédiction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
def get_prediction_history(
    hours: int = 12,
    db: Session = Depends(get_db)
):
    """
    Récupère l'historique des prédictions
    
    Args:
        hours: Nombre d'heures (défaut: 12)
    
    Returns:
        Historique des prédictions
    """
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    predictions = db.query(PredictionData).filter(
        PredictionData.prediction_made_at >= cutoff_time
    ).order_by(PredictionData.prediction_made_at).all()
    
    if not predictions:
        raise HTTPException(status_code=404, detail="Aucune prédiction disponible")
    
    return {
        "period_hours": hours,
        "count": len(predictions),
        "predictions": predictions
    }
