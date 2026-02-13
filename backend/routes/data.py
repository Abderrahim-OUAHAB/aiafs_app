"""
Routes API pour les données historiques et en temps réel
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta
from typing import List

from database import get_db, WaterLevelData
from schemas import WaterLevelResponse, WaterLevelHistorical
from config import settings

router = APIRouter(prefix="/api/data", tags=["Data"])


@router.get("/current", response_model=WaterLevelResponse)
def get_current_water_level(db: Session = Depends(get_db)):
    """
    Récupère le niveau d'eau actuel (dernière mesure)
    
    Returns:
        Dernier niveau d'eau enregistré
    """
    result = db.query(WaterLevelData).order_by(
        desc(WaterLevelData.timestamp)
    ).first()
    
    if not result:
        raise HTTPException(status_code=404, detail="Aucune donnée disponible")
    
    return result


@router.get("/historical", response_model=WaterLevelHistorical)
def get_historical_water_level(
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """
    Récupère les données historiques des dernières N heures
    
    Args:
        hours: Nombre d'heures à récupérer (défaut: 24)
    
    Returns:
        Données historiques avec métadonnées
    """
    if hours < 1 or hours > 168:  # Max 7 jours
        raise HTTPException(
            status_code=400,
            detail="Nombre d'heures invalide (1-168)"
        )
    
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    results = db.query(WaterLevelData).filter(
        WaterLevelData.timestamp >= cutoff_time
    ).order_by(WaterLevelData.timestamp).all()
    
    if not results:
        raise HTTPException(status_code=404, detail="Aucune donnée disponible")
    
    return {
        "station_name": settings.STATION_NAME,
        "data": results,
        "date_range": {
            "start": results[0].timestamp,
            "end": results[-1].timestamp
        }
    }


@router.get("/statistics")
def get_statistics(
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """
    Récupère les statistiques sur les données
    
    Args:
        hours: Nombre d'heures (défaut: 24)
    
    Returns:
        Statistiques (min, max, mean, std)
    """
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    results = db.query(WaterLevelData).filter(
        WaterLevelData.timestamp >= cutoff_time
    ).all()
    
    if not results:
        raise HTTPException(status_code=404, detail="Aucune donnée disponible")
    
    levels = [r.level_meters for r in results]
    
    import numpy as np
    return {
        "period_hours": hours,
        "data_points": len(results),
        "min_level": float(np.min(levels)),
        "max_level": float(np.max(levels)),
        "mean_level": float(np.mean(levels)),
        "std_level": float(np.std(levels)),
        "first_timestamp": results[0].timestamp,
        "last_timestamp": results[-1].timestamp
    }


@router.post("/add-measurement")
def add_measurement(
    measurement: WaterLevelResponse,
    db: Session = Depends(get_db)
):
    """
    Ajoute une nouvelle mesure (pour l'intégration avec Hub'Eau)
    
    Args:
        measurement: Donnée de niveau d'eau
    
    Returns:
        Mesure ajoutée
    """
    db_measurement = WaterLevelData(
        timestamp=measurement.timestamp,
        level_meters=measurement.level_meters,
        flow_rate=measurement.flow_rate,
        rainfall_mm=measurement.rainfall_mm,
        source=measurement.source
    )
    db.add(db_measurement)
    db.commit()
    db.refresh(db_measurement)
    
    return db_measurement
