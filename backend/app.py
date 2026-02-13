"""
AIAFS Monitor API V1.0 - Application principale FastAPI
Tableau de bord de prévision des crues en temps réel
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime

from config import settings
from database import init_db, get_db
from routes import data, predictions, kpis, alerts

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialiser l'app FastAPI
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION,
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# ============ Middleware CORS ============
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ Initialisation ============
@app.on_event("startup")
async def startup_event():
    """Initialiser la base de données au démarrage"""
    logger.info("=" * 60)
    logger.info("🚀 AIAFS Monitor API V1.0 - Démarrage")
    logger.info("=" * 60)
    
    try:
        init_db()
        logger.info(f"✓ Connecté à: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
        logger.info(f"✓ Station: {settings.STATION_NAME}")
        logger.info(f"✓ Seuils: Normal={settings.THRESHOLD_NORMAL}m, Vigilance={settings.THRESHOLD_VIGILANCE}m, Alerte={settings.THRESHOLD_ALERT}m")
        logger.info("✓ API prête à recevoir les requêtes")
        logger.info("=" * 60)
    except Exception as e:
        logger.warning(f"⚠️  Impossible de se connecter à la base de données: {e}")
        logger.warning("⚠️  L'API fonctionnera en mode DÉMO sans persistence")
        logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Logs au démarrage"""
    logger.info("✓ API arrêtée")


# ============ Routes Racine ============
@app.get("/")
def read_root():
    """Endpoint racine - informations sur l'API"""
    return {
        "application": "AIAFS Monitor",
        "version": settings.API_VERSION,
        "status": "online",
        "station": settings.STATION_NAME,
        "timestamp": datetime.utcnow().isoformat(),
        "documentation": "/api/docs",
        "endpoints": {
            "data": "/api/data",
            "predictions": "/api/predictions",
            "kpis": "/api/kpis",
            "alerts": "/api/alerts"
        }
    }


@app.get("/health")
def health_check():
    """Vérification de l'état de l'application"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/api/dashboard")
def get_full_dashboard(db=Depends(get_db)):
    """
    Endpoint complet du tableau de bord
    Combine données, prédictions, KPIs et alertes
    """
    from datetime import timedelta
    import random
    
    try:
        # Try to get real data first
        from routes.data import get_current_water_level, get_historical_water_level
        from routes.predictions import predict_5_hours
        from routes.kpis import get_kpis
        from routes.alerts import get_active_alerts
        
        current = get_current_water_level(db)
        historical = get_historical_water_level(24, db)
        predictions_data = predict_5_hours(db)
        kpis_data = get_kpis(db)
        alerts_data = get_active_alerts(db)
        
        return {
            "station": settings.STATION_NAME,
            "map_center": settings.map_center,
            "current_data": current,
            "historical_data": historical,
            "predictions": predictions_data,
            "kpis": kpis_data,
            "alerts": alerts_data,
            "last_updated": datetime.utcnow()
        }
    except Exception as e:
        logger.warning(f"Database error, returning demo data: {type(e).__name__}")
        
        # Return safe demo data
        now = datetime.utcnow()
        
        # Generate realistic demo data
        demo_historical = []
        current_level = 2.3
        for i in range(24):
            timestamp = now - timedelta(hours=24-i)
            level = current_level + random.uniform(-0.3, 0.1)
            demo_historical.append({
                "timestamp": timestamp.isoformat(),
                "level_meters": round(level, 2),
                "quality": "good"
            })
        
        demo_predictions = []
        for i in range(1, 6):
            pred_time = now + timedelta(hours=i)
            pred_level = current_level + (i * 0.05)
            demo_predictions.append({
                "predicted_timestamp": pred_time.isoformat(),
                "predicted_level": round(pred_level, 2),
                "confidence": 0.85
            })
        
        return {
            "station": "Liane a Boulogne-sur-Mer",
            "map_center": {"lat": 50.7394, "lon": 1.6104},
            "current_data": {
                "timestamp": now.isoformat(),
                "level_meters": round(current_level, 2),
                "quality": "good"
            },
            "historical_data": demo_historical,
            "predictions": {
                "predictions": demo_predictions,
                "model": "SimplePredictor",
                "timestamp": now.isoformat()
            },
            "kpis": {
                "current_level": current_level,
                "level_status": "normal",
                "last_24h_min": 1.9,
                "last_24h_max": 2.7,
                "estimated_peak_time": "10:30",
                "rate_of_change": 0.05,
                "trend": {
                    "direction": "rising",
                    "percentage": 2.3,
                    "symbol": "↑"
                }
            },
            "alerts": {
                "active_alerts": [],
                "total_alerts_24h": 0
            },
            "last_updated": now.isoformat()
        }


# ============ Inclusion des Routeurs ============
app.include_router(data.router)
app.include_router(predictions.router)
app.include_router(kpis.router)
app.include_router(alerts.router)


# ============ Exception Handlers ============
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Gestion des routes non trouvées"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "detail": f"L'endpoint {request.url.path} n'existe pas",
            "documentation": "/api/docs"
        }
    )


@app.exception_handler(500)
async def server_error_handler(request, exc):
    """Gestion des erreurs serveur"""
    logger.error(f"Erreur serveur: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "Une erreur est survenue. Consulter les logs."
        }
    )


# ============ Lancer l'application ============
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
