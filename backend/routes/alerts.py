"""
Routes API pour les alertes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta

from database import get_db, WaterLevelData, AlertHistory
from schemas import AlertResponse, AlertsResponse
from config import settings

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=AlertsResponse)
def get_active_alerts(db: Session = Depends(get_db)):
    """
    Récupère toutes les alertes actuelles
    
    Returns:
        Alertes actives et métadonnées
    """
    # Récupérer les alertes non résolues
    active_alerts = db.query(AlertHistory).filter(
        AlertHistory.resolved_at.is_(None)
    ).order_by(AlertHistory.triggered_at.desc()).all()
    
    # Déterminer le plus haut niveau d'alerte
    alert_types = [a.alert_type for a in active_alerts]
    highest_level = None
    if "alert" in alert_types:
        highest_level = "alert"
    elif "vigilance" in alert_types:
        highest_level = "vigilance"
    elif "info" in alert_types:
        highest_level = "info"
    
    return {
        "active_alerts": active_alerts,
        "alert_count": len(active_alerts),
        "highest_alert_level": highest_level,
        "last_updated": datetime.utcnow()
    }


@router.get("/current-level")
def get_alert_for_current_level(db: Session = Depends(get_db)):
    """
    Détermine si une alerte doit être levée basée sur le niveau actuel
    
    Returns:
        Message d'alerte si applicable
    """
    current = db.query(WaterLevelData).order_by(
        WaterLevelData.timestamp.desc()
    ).first()
    
    if not current:
        return {"alert": None, "message": "Aucune donnée"}
    
    level = current.level_meters
    
    # Vérifier les seuils
    if level >= settings.THRESHOLD_ALERT:
        alert_type = "alert"
        message = f"🔴 ALERTE CRUE : Niveau à {level:.2f}m (seuil: {settings.THRESHOLD_ALERT}m)"
    elif level >= settings.THRESHOLD_VIGILANCE:
        alert_type = "vigilance"
        message = f"🟠 VIGILANCE : Niveau à {level:.2f}m (seuil: {settings.THRESHOLD_VIGILANCE}m)"
    else:
        alert_type = None
        message = f"🟢 Normal : Niveau à {level:.2f}m"
    
    return {
        "alert_type": alert_type,
        "current_level": level,
        "message": message,
        "timestamp": current.timestamp
    }


@router.post("/trigger")
def trigger_alert(
    alert_type: str,
    level: float,
    message: str,
    db: Session = Depends(get_db)
):
    """
    Crée une nouvelle alerte
    
    Args:
        alert_type: "info", "vigilance", ou "alert"
        level: Niveau d'eau ayant déclenché l'alerte
        message: Message d'alerte
    
    Returns:
        Alerte créée
    """
    if alert_type not in ["info", "vigilance", "alert"]:
        raise HTTPException(status_code=400, detail="Type d'alerte invalide")
    
    alert = AlertHistory(
        alert_type=alert_type,
        alert_level=level,
        message=message
    )
    
    db.add(alert)
    db.commit()
    db.refresh(alert)
    
    return {
        "id": alert.id,
        "alert_type": alert.alert_type,
        "message": alert.message,
        "triggered_at": alert.triggered_at
    }


@router.post("/resolve/{alert_id}")
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """
    Marque une alerte comme résolue
    
    Args:
        alert_id: ID de l'alerte
    
    Returns:
        Alerte résolue
    """
    alert = db.query(AlertHistory).filter(
        AlertHistory.id == alert_id
    ).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alerte non trouvée")
    
    alert.resolved_at = datetime.utcnow()
    db.commit()
    db.refresh(alert)
    
    return alert


@router.get("/history")
def get_alert_history(hours: int = 24, db: Session = Depends(get_db)):
    """
    Récupère l'historique des alertes
    
    Args:
        hours: Nombre d'heures (défaut: 24)
    
    Returns:
        Historique des alertes
    """
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    alerts = db.query(AlertHistory).filter(
        AlertHistory.triggered_at >= cutoff_time
    ).order_by(AlertHistory.triggered_at.desc()).all()
    
    return {
        "period_hours": hours,
        "alert_count": len(alerts),
        "alerts": alerts
    }
