"""
Schémas Pydantic pour validation des données et sérialisation JSON
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# ============ Water Level Data ============

class WaterLevelBase(BaseModel):
    """Données de base du niveau d'eau"""
    timestamp: datetime
    level_meters: float
    flow_rate: Optional[float] = None
    rainfall_mm: Optional[float] = None
    source: str = "hubeaux"


class WaterLevelCreate(WaterLevelBase):
    """Schéma pour créer un nouveau niveau d'eau"""
    pass


class WaterLevelResponse(WaterLevelBase):
    """Schéma pour répondre avec un niveau d'eau"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class WaterLevelHistorical(BaseModel):
    """Données historiques avec points multiples"""
    station_name: str
    data: List[WaterLevelResponse]
    date_range: dict  # {"start": datetime, "end": datetime}
    
    class Config:
        from_attributes = True


# ============ Predictions ============

class PredictionBase(BaseModel):
    """Données de base d'une prédiction"""
    predicted_timestamp: datetime
    predicted_level: float
    confidence_interval_lower: Optional[float] = None
    confidence_interval_upper: Optional[float] = None


class PredictionCreate(PredictionBase):
    """Schéma pour créer une prédiction"""
    model_version: str = "1.0"


class PredictionResponse(PredictionBase):
    """Schéma pour répondre avec une prédiction"""
    id: int
    model_version: str
    prediction_made_at: datetime
    
    class Config:
        from_attributes = True


class PredictionsResponse(BaseModel):
    """Ensemble de prédictions (5h)"""
    current_level: float
    last_updated: datetime
    predictions: List[PredictionResponse]
    trend: str  # "rising", "stable", "falling"
    estimated_peak_hour: Optional[int] = None  # Heures avant le pic
    
    class Config:
        from_attributes = True


# ============ KPIs ============

class TrendIndicator(BaseModel):
    """Indicateur de tendance"""
    direction: str  # "up", "down", "stable"
    percentage: float  # % de changement
    symbol: str  # "↑", "↓", "→"
    description: str


class KPI(BaseModel):
    """Indicateurs clés de performance"""
    current_level: float
    level_status: str  # "normal", "vigilance", "alert"
    trend: TrendIndicator
    estimated_peak_time: Optional[str] = None  # "dans 3h30"
    rate_of_change: float  # m/h
    last_24h_min: float
    last_24h_max: float
    last_updated: datetime


# ============ Alerts ============

class AlertBase(BaseModel):
    """Alerte de base"""
    alert_type: str  # "info", "vigilance", "alert"
    message: str
    alert_level: float


class AlertCreate(AlertBase):
    """Schéma pour créer une alerte"""
    pass


class AlertResponse(AlertBase):
    """Schéma pour répondre avec une alerte"""
    id: int
    triggered_at: datetime
    resolved_at: Optional[datetime] = None
    is_active: bool
    
    class Config:
        from_attributes = True


class AlertsResponse(BaseModel):
    """Ensemble des alertes actuelles"""
    active_alerts: List[AlertResponse]
    alert_count: int
    highest_alert_level: Optional[str] = None  # "info", "vigilance", "alert"
    last_updated: datetime


# ============ Dashboard Response ============

class DashboardResponse(BaseModel):
    """Réponse complète du tableau de bord"""
    station_name: str
    map_center: dict
    current_data: WaterLevelResponse
    historical_data: List[WaterLevelResponse]
    predictions: PredictionsResponse
    kpis: KPI
    alerts: AlertsResponse
    last_updated: datetime


# ============ Error Responses ============

class ErrorResponse(BaseModel):
    """Réponse d'erreur standard"""
    error: str
    detail: Optional[str] = None
    status_code: int


class ValidationErrorResponse(BaseModel):
    """Réponse d'erreur de validation"""
    errors: List[dict]
    status_code: int = 422
