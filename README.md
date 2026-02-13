# AIAFS Monitor V1.0 - Tableau de Bord de Prévision de Crues

**AIAFS Monitor** est une application web décisionnelle pour la prévision des crues en temps réel sur la Liane, inspirée de [vigicrues.gouv.fr](https://www.vigicrues.gouv.fr/).

## 🎯 Fonctionnalités

### Phase 1 (MVP)
- **Carte Interactive** : Visualisation cartographique de la zone d'observation avec indicateurs de risque
  - 🟢 Vert : Niveau < 2m (Normal)
  - 🟠 Orange : Niveau 2-3m (Vigilance)
  - 🔴 Rouge : Niveau > 3.8m (Alerte Crue)

- **Hydrogramme Prédictif** : Double courbe montrant données historiques vs prédictions ML
  - Ligne bleue continue : données réelles (dernières 24h)
  - Ligne rouge pointillée : prédictions (5 prochaines heures)

- **Indicateurs Clés (KPIs)**
  - Tendance (↑↓) d'évolution du niveau
  - Estimation du temps avant pic
  - Vitesse de montée des eaux

- **Système d'Alertes**
  - Bandeaux d'alerte en temps réel
  - Notifications visuelles et sonores
  - Seuils configurables

## 🛠️ Architecture Technique

### Stack
- **Backend** : FastAPI (Python)
- **Frontend** : React + TypeScript
- **Base de Données** : PostgreSQL
- **ML** : Random Forest (modèle sklearn)
- **Cartes** : Leaflet + OpenStreetMap
- **Graphiques** : Chart.js / Plotly.js

### Structure du Projet
```
aiafs-monitor/
├── backend/                    # API FastAPI
│   ├── app.py                 # Application principale
│   ├── config.py              # Configuration
│   ├── database.py            # Connexion PostgreSQL
│   ├── models.py              # Modèles SQLAlchemy
│   ├── schemas.py             # Schémas Pydantic
│   ├── routes/                # Routeurs API
│   │   ├── data.py            # Données historiques
│   │   ├── predictions.py     # Prédictions ML
│   │   └── alerts.py          # Gestion des alertes
│   ├── ml/                    # Modèles ML
│   │   ├── predictor.py       # Classe de prédiction
│   │   └── models/            # Modèles sauvegardés (.pkl)
│   ├── utils/                 # Utilitaires
│   │   └── data_processor.py  # Traitement des données
│   └── requirements.txt       # Dépendances
│
├── frontend/                  # App React
│   ├── src/
│   │   ├── components/        # Composants React
│   │   │   ├── Map.tsx        # Carte interactive
│   │   │   ├── Hydrograph.tsx # Hydrogramme
│   │   │   ├── KPIs.tsx       # Indicateurs Key
│   │   │   ├── AlertBanner.tsx# Alertes
│   │   │   └── Dashboard.tsx  # Tableau principal
│   │   ├── services/          # API calls
│   │   │   └── apiClient.ts   # Client HTTP
│   │   ├── types/             # Types TypeScript
│   │   ├── App.tsx            # Composant root
│   │   └── index.tsx          # Point d'entrée
│   ├── public/
│   └── package.json
│
├── docs/                      # Documentation
│   ├── API.md                 # Documentation API
│   └── INSTALL.md             # Guide installation
│
└── README.md                  # Ce fichier
```

## 🚀 Installation Rapide

### Prérequis
- Python 3.9+
- Node.js 16+
- PostgreSQL 12+

### Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
# L'API sera disponible sur http://localhost:8000
```

### Frontend
```bash
cd frontend
npm install
npm start
# L'app sera disponible sur http://localhost:3000
```

## 📊 API Endpoints

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/data/current` | GET | Niveau d'eau actuel |
| `/api/data/historical` | GET | Données historiques (24h) |
| `/api/predictions` | GET | Prédictions 5 heures |
| `/api/kpis` | GET | Indicateurs clés |
| `/api/alerts` | GET | État des alertes |

## 🔌 Configuration PostgreSQL

```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'aiafs_db',
    'user': 'user',
    'password': 'root',
    'port': '5432'
}
```

**Créer la base de données :**
```sql
CREATE DATABASE aiafs_db;
-- Les tables seront créées automatiquement au premier démarrage
```

## 📈 Exemple de Prédiction Récursive

Le modèle ML fait des prédictions à T+1h. Pour prédir les 5 heures suivantes :

```
T=14h : Prédiction pour 15h → 3.2m ✓
T=15h : Utiliser la prédiction précédente + nouvelles données → 3.4m ✓
T=16h : Chaîner les prédictions → 3.6m ✓
T=17h : Prédiction T+5 = 3.8m (ALERTE!) 🔴
```

## 🎨 Interface Utilisateur

### Dashboard Principal
- Header avec logo et heure UTC
- Carte interactive (50% du viewport)
- Hydrogramme (30%)
- KPIs et alertes (20%)

### Responsive Design
- Desktop : Vue complète
- Tablette : 2 colonnes
- Mobile : Vue stackée

## 🔐 Sécurité

- CORS configuré pour localhost:3000
- Authentification JWT (phase 2)
- Validation des données avec Pydantic
- SQL Injection protection via SQLAlchemy ORM

## 📝 Licence

Projet académique/professionnel - 2026

## 👨‍💻 Support

Pour des questions sur l'installation ou l'utilisation, consultez [INSTALL.md](docs/INSTALL.md)
