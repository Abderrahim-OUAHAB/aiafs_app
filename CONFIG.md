# Configuration Globale - AIAFS Monitor

## Informations Générales
- **Nom**: AIAFS Monitor
- **Version**: 1.0.0  
- **Description**: Tableau de bord de prévision des crues
- **Auteur**: AIAFS Team
- **Date**: 2026-02-13

## Stack Technologique

### Backend
- **Framework**: FastAPI 0.104+
- **Python**: 3.9+
- **ORM**: SQLAlchemy 2.0+
- **BD**: PostgreSQL 12+
- **ML**: scikit-learn (Random Forest)

### Frontend
- **Framework**: React 18+
- **Langage**: TypeScript 5+
- **Styling**: Tailwind CSS 3+
- **HTTP**: Axios
- **Graphiques**: Recharts
- **Cartes**: Leaflet + React-Leaflet

### Infrastructure
- **BD**: PostgreSQL 12+
- **Serveur**: Uvicorn
- **Déploiement**: Docker (Phase 2)

## Localisation

**Station**: Liane à Boulogne-sur-Mer  
**Latitude**: 50.7394  
**Longitude**: 1.6104  
**Zone**: Côte Nord-Pas-de-Calais, France

## Seuils d'Eau (en mètres)

| Seuil | Valeur | Signification |
|-------|--------|---------------|
| Normal | < 2.0m | Situation habituelle 🟢 |
| Vigilance | 2.0-3.0m | Surveillance requise 🟠 |
| Alerte | > 3.0m | Débordement imminent 🔴 |
| Critique | > 3.8m | Alerte maximale |

## Ports Utilisés

| Service | Port | Environnement |
|---------|------|---------------|
| Backend API | 8000 | Dev/Prod |
| Frontend | 3000 | Dev |
| PostgreSQL | 5432 | Dev/Prod |

## Variables d'Environnement Critiques

```
# PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=aiafs_db
DB_USER=user
DB_PASSWORD=root

# API
API_PORT=8000
DEBUG=true

# Localisation
MAP_CENTER_LAT=50.7394
MAP_CENTER_LNG=1.6104
```

## Répertoires Clés

```
aiafs-monitor/
├── backend/                 # API FastAPI
│   ├── app.py              # Point d'entrée
│   ├── config.py           # Configuration
│   ├── database.py         # PostgreSQL
│   ├── ml/                 # Modèles ML
│   └── routes/             # Endpoints API
│
├── frontend/               # App React
│   ├── src/
│   │   ├── components/     # Composants
│   │   ├── services/       # API client
│   │   └── types/          # Types TS
│   └── public/
│
├── docs/                   # Documentation
│   ├── INSTALL.md          # Guide install
│   ├── API.md              # Doc API
│   └── ROADMAP.md          # Feuille de route
│
└── insert_demo_data.py     # Data fictive
```

## Commandes de Démarrage

### Développement

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
bash start.sh
```

### Manuel

**Backend:**
```bash
cd backend && python app.py
```

**Frontend:**
```bash
cd frontend && npm start
```

## Endpoints API Principaux

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/dashboard` | GET | Tableau complet |
| `/api/data/current` | GET | Niveau actuel |
| `/api/predictions/5hours` | GET | Prédictions 5h |
| `/api/kpis` | GET | Indicateurs |
| `/api/alerts` | GET | Alertes actives |

## Checklist Démarrage

- [ ] PostgreSQL installé et démarré
- [ ] Python 3.9+ installé
- [ ] Node.js 16+ installé
- [ ] `pip install -r backend/requirements.txt`
- [ ] `cd frontend && npm install`
- [ ] Base de données créée (`aiafs_db`)
- [ ] Données démo chargées (`python insert_demo_data.py`)
- [ ] Backend fonctionnel (`http://localhost:8000/health`)
- [ ] Frontend accessible (`http://localhost:3000`)

## Documentation

- **README.md** - Vue d'ensemble projet
- **docs/INSTALL.md** - Installation détaillée
- **docs/API.md** - Référence API complète
- **docs/ROADMAP.md** - Feuille de route future

## Support / Contact

Pour les issues ou questions:
1. Consulter la documentation
2. Vérifier les logs (terminal backend/frontend)
3. Tester health checks (`/health`)

## Licence

Projet académique - 2026

---
**Dernière mise à jour**: 2026-02-13
