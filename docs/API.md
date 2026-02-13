# Documentation API - AIAFS Monitor V1.0

## Base URL

```
http://localhost:8000
```

## Authentification

Actuellement sans authentification. Phase 2 prévoit JWT.

## Endpoints

### Données (Data)

#### GET `/api/data/current`
Récupère le niveau d'eau actuel (dernière mesure)

**Response:**
```json
{
  "id": 1,
  "timestamp": "2026-02-13T10:30:00",
  "level_meters": 2.45,
  "flow_rate": 24.5,
  "rainfall_mm": 2.3,
  "source": "hubeaux"
}
```

#### GET `/api/data/historical?hours=24`
Récupère les données historiques

**Parameters:**
- `hours` (int): Nombre d'heures (1-168)

**Response:**
```json
{
  "station_name": "Liane à Boulogne-sur-Mer",
  "data": [...],
  "date_range": {
    "start": "2026-02-12T10:30:00",
    "end": "2026-02-13T10:30:00"
  }
}
```

#### GET `/api/data/statistics?hours=24`
Récupère les statistiques

**Response:**
```json
{
  "period_hours": 24,
  "data_points": 144,
  "min_level": 2.0,
  "max_level": 3.2,
  "mean_level": 2.5,
  "std_level": 0.3
}
```

### Prédictions (Predictions)

#### GET `/api/predictions/5hours`
Prédit les 5 prochaines heures (prédictions récursives)

**Response:**
```json
{
  "current_level": 2.45,
  "last_updated": "2026-02-13T10:30:00",
  "predictions": [
    {
      "predicted_timestamp": "2026-02-13T11:30:00",
      "predicted_level": 2.58,
      "confidence_interval_lower": 2.38,
      "confidence_interval_upper": 2.78,
      "model_version": "1.0"
    },
    ...
  ],
  "trend": "rising",
  "estimated_peak_hour": 3
}
```

#### GET `/api/predictions/next-hour`
Prédit pour T+1h seulement

**Response:**
```json
{
  "current_level": 2.45,
  "predicted_level": 2.58,
  "predicted_timestamp": "2026-02-13T11:30:00",
  "confidence": 0.85,
  "change": 0.13,
  "last_updated": "2026-02-13T10:30:00"
}
```

### KPIs

#### GET `/api/kpis`
Récupère tous les indicateurs clés

**Response:**
```json
{
  "current_level": 2.45,
  "level_status": "normal",
  "trend": {
    "direction": "rising",
    "percentage": 5.2,
    "symbol": "↑",
    "description": "Niveau en montée"
  },
  "estimated_peak_time": "dans 3h30",
  "rate_of_change": 0.0450,
  "last_24h_min": 2.0,
  "last_24h_max": 3.2,
  "last_updated": "2026-02-13T10:30:00"
}
```

#### GET `/api/kpis/trend`
Seulement la tendance

#### GET `/api/kpis/status`
Seulement le statut

**Response:**
```json
{
  "status": "normal",
  "level": 2.45,
  "color": "#22C55E",
  "symbol": "🟢",
  "message": "Situation normale",
  "updated_at": "2026-02-13T10:30:00"
}
```

### Alertes (Alerts)

#### GET `/api/alerts`
Récupère les alertes actives

**Response:**
```json
{
  "active_alerts": [
    {
      "id": 1,
      "alert_type": "vigilance",
      "message": "Niveau > 3m",
      "alert_level": 3.2,
      "triggered_at": "2026-02-13T10:15:00",
      "resolved_at": null,
      "is_active": true
    }
  ],
  "alert_count": 1,
  "highest_alert_level": "vigilance",
  "last_updated": "2026-02-13T10:30:00"
}
```

#### GET `/api/alerts/current-level`
Vérifier si une alerte doit être levée

#### POST `/api/alerts/trigger`
Créer une alerte manuellement

**Body:**
```json
{
  "alert_type": "alert",
  "level": 3.9,
  "message": "Débordement prévu"
}
```

### Dashboard Complet

#### GET `/api/dashboard`
Endpoint master retournant tous les données

**Response:**
```json
{
  "station": "Liane à Boulogne-sur-Mer",
  "map_center": {
    "lat": 50.7394,
    "lng": 1.6104,
    "zoom": 10
  },
  "current_data": {...},
  "historical_data": [...],
  "predictions": {...},
  "kpis": {...},
  "alerts": {...},
  "last_updated": "2026-02-13T10:30:00"
}
```

### Health Check

#### GET `/health`
Vérifier que l'API est opérationnelle

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-13T10:30:00"
}
```

#### GET `/`
Informations sur l'API

## Codes de Statut HTTP

| Code | Signification |
|------|---------------|
| 200 | Succès |
| 400 | Requête invalide |
| 404 | Ressource non trouvée |
| 500 | Erreur serveur |

## Formats de Réponse

Toutes les réponses sont en JSON.

**Erreur:**
```json
{
  "error": "Not Found",
  "detail": "description",
  "status_code": 404
}
```

## Limites

- Historique : max 7 jours (168 heures)
- Prédictions : 5 heures maximum
- Rafraîchissement frontend : toutes les 5 minutes

## Notes Techniques

### Prédiction Récursive

Le modèle prédit à T+1h. Pour les 5 heures:

```
T14:00: Prédiction base → T15:00 = 2.58m
T15:00: Utilise prédiction T14:00 → T16:00 = 2.71m
T16:00: Utilise prédiction T15:00 → T17:00 = 2.84m
T17:00: Utilise prédiction T16:00 → T18:00 = 2.97m (ALERTE!)
T18:00: Utilise prédiction T17:00 → T19:00 = 3.10m
```

### Confiance des Prédictions

Basée sur la variance des données historiques:
- Données stables → confiance  haute (0.8-1.0)
- Données volatiles → confiance faible (0.4-0.6)

### Seuils Configurables

Par défaut:
- Normal: < 2.0m
- Vigilance: 2.0-3.0m  
- Alerte: > 3.0m

Modifier dans `backend/config.py`

---
**Dernière mise à jour**: 2026-02-13  
**API Version**: 1.0.0
