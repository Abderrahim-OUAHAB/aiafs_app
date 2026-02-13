"""
Routes API pour les KPIs (Indicateurs Clés)
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from database import get_db, WaterLevelData
from schemas import KPI, TrendIndicator
from utils.data_processor import DataProcessor, get_status_level
from config import settings

router = APIRouter(prefix="/api/kpis", tags=["KPIs"])


@router.get("", response_model=KPI)
def get_kpis(db: Session = Depends(get_db)):
    """
    Récupère les indicateurs clés de performance
    
    Returns:
        KPIs: tendance, status, vitesse de changement, etc.
    """
    # Récupérer données actuelles
    current = db.query(WaterLevelData).order_by(
        WaterLevelData.timestamp.desc()
    ).first()
    
    if not current:
        raise HTTPException(status_code=404, detail="Aucune donnée")
    
    current_level = current.level_meters
    
    # Récupérer historique 24h
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    history = db.query(WaterLevelData).filter(
        WaterLevelData.timestamp >= cutoff_time
    ).order_by(WaterLevelData.timestamp).all()
    
    if not history:
        raise HTTPException(status_code=404, detail="Aucune données historiques")
    
    levels = [h.level_meters for h in history]
    
    # Calculer la tendance
    trend_direction, trend_percent = DataProcessor.calculate_trend(levels)
    
    # Symbole de tendance
    if trend_direction == "rising":
        symbol = "↑"
    elif trend_direction == "falling":
        symbol = "↓"
    else:
        symbol = "→"
    
    # Vitesse de changement
    rate_of_change = DataProcessor.calculate_rate_of_change(levels)
    
    # Déterminer le statut
    thresholds = {
        "normal": settings.THRESHOLD_NORMAL,
        "vigilance": settings.THRESHOLD_VIGILANCE,
    }
    level_status = get_status_level(current_level, thresholds)
    
    # Estimer le pic (nécessite les prédictions, pour l'instant None)
    estimated_peak_time = None
    
    return {
        "current_level": round(current_level, 2),
        "level_status": level_status,
        "trend": TrendIndicator(
            direction=trend_direction,
            percentage=trend_percent,
            symbol=symbol,
            description=f"Niveau {'en montée' if trend_direction == 'rising' else 'en baisse' if trend_direction == 'falling' else 'stable'}"
        ),
        "estimated_peak_time": estimated_peak_time,
        "rate_of_change": round(rate_of_change, 4),
        "last_24h_min": min(levels),
        "last_24h_max": max(levels),
        "last_updated": current.timestamp
    }


@router.get("/trend")
def get_trend(db: Session = Depends(get_db)):
    """
    Récupère uniquement la tendance (↑↓→)
    """
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    history = db.query(WaterLevelData).filter(
        WaterLevelData.timestamp >= cutoff_time
    ).order_by(WaterLevelData.timestamp).all()
    
    if not history:
        raise HTTPException(status_code=404, detail="Aucune donnée")
    
    levels = [h.level_meters for h in history]
    direction, percent = DataProcessor.calculate_trend(levels)
    
    symbol = "↑" if direction == "rising" else "↓" if direction == "falling" else "→"
    
    return {
        "direction": direction,
        "percentage": percent,
        "symbol": symbol,
        "description": f"Variation {percent}% sur 24h"
    }


@router.get("/status")
def get_status(db: Session = Depends(get_db)):
    """
    Récupère le statut actuel (normal/vigilance/alerte)
    """
    current = db.query(WaterLevelData).order_by(
        WaterLevelData.timestamp.desc()
    ).first()
    
    if not current:
        raise HTTPException(status_code=404, detail="Aucune donnée")
    
    thresholds = {
        "normal": settings.THRESHOLD_NORMAL,
        "vigilance": settings.THRESHOLD_VIGILANCE,
    }
    
    status = get_status_level(current.level_meters, thresholds)
    
    # Couleurs et symboles
    colors = {
        "normal": "#22C55E",
        "vigilance": "#F97316",
        "alert": "#DC2626"
    }
    
    symbols = {
        "normal": "🟢",
        "vigilance": "🟠",
        "alert": "🔴"
    }
    
    messages = {
        "normal": "Situation normale",
        "vigilance": "Vigilance requise",
        "alert": "ALERTE CRUE"
    }
    
    return {
        "status": status,
        "level": round(current.level_meters, 2),
        "color": colors[status],
        "symbol": symbols[status],
        "message": messages[status],
        "updated_at": current.timestamp
    }
