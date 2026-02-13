# Démarrage Rapide - AIAFS Monitor V1.0

Vous avez créé une application complète. Voici les étapes pour la lancer :

## 📋 Prérequis (5 min)

```bash
# Vérifier les installations
python --version      # Python 3.9+
node --version        # Node.js 16+
npm --version         # npm
psql --version        # PostgreSQL 12+
```

## 🚀 Démarrage (15 min)

### 0️⃣ Préparation de la Base de Données

```bash
# Créer la base (une seule fois)
psql -U postgres -c "CREATE DATABASE aiafs_db;"
psql -U postgres aiafs_db -c "CREATE USER \"user\" WITH PASSWORD 'root'; GRANT ALL ON DATABASE aiafs_db TO \"user\";"
```

### 1️⃣ Backend FastAPI

```bash
# Installation
cd backend
pip install -r requirements.txt

# Créer un modèle ML de démonstration
cd ..
python create_demo_model.py

# Charger des données fictives
python insert_demo_data.py

# Démarrer l'API
cd backend
python app.py
```

**Checkpoints:**
- Terminal affiche: `✓ API prête à recevoir les requêtes`
- Tester: `curl http://localhost:8000/health`
- Docs: http://localhost:8000/api/docs

### 2️⃣ Frontend React

```bash
# Installation (dans une autre fenêtre de terminal)
cd frontend
npm install

# Démarrer
npm start
```

**Checkpoints:**
- Terminal affiche: `webpack compiled successfully`
- Navigateur ouvre: http://localhost:3000
- Vous voyez le dashboard

## ✅ Vérifications

### Connexion à l'API
```bash
curl http://localhost:8000/api/dashboard
```

### Base de données
```bash
psql -U user -d aiafs_db -c "SELECT COUNT(*) FROM water_level_data;"
```

### Modèle ML
```bash
python -c "import pickle; m = pickle.load(open('backend/ml/models/random_forest_model.pkl', 'rb')); print('Modèle chargé:', type(m))"
```

## 🎯 Exploration

### Endpoints clés

| URL | Description |
|-----|-------------|
| http://localhost:8000/ | Info API |
| http://localhost:8000/api/docs | Tests interactifs |
| http://localhost:3000 | Dashboard complet |

### Tester l'API

```bash
# Niveau actuel
curl http://localhost:8000/api/data/current

# Prédictions 5h
curl http://localhost:8000/api/predictions/5hours

# KPIs
curl http://localhost:8000/api/kpis

# Alertes
curl http://localhost:8000/api/alerts
```

## 🔧 Dépannage Rapide

### "Connexion à PostgreSQL refusée"
```bash
# Windows: Services → PostgreSQL → Actif
# Linux: sudo service postgresql start
# Mac: brew services start postgresql
```

### "Port 8000 déjà utilisé"
```bash
# Vérifier le processus
lsof -i :8000  # ou netstat -ano | findstr :8000
kill <PID>
```

### "npm ERR! code ERESOLVE"
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
npm start
```

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
cd backend
pip install -r requirements.txt
```

## 📊 Données de Test

Des données fictives sont automatiquement chargées. Pour plus:

```bash
# Charger à nouveau
python insert_demo_data.py

# Visualiser les données
psql -U user -d aiafs_db -c "
  SELECT timestamp, level_meters, flow_rate 
  FROM water_level_data 
  ORDER BY timestamp DESC 
  LIMIT 10;
"
```

## 🎨 Personnalisation

### Changer les seuils d'eau
Éditer `backend/config.py`:
```python
THRESHOLD_NORMAL = 2.0
THRESHOLD_VIGILANCE = 3.0
THRESHOLD_ALERT = 3.8
```

### Développer un composant React
```bash
# Créer un nouveau composant
touch frontend/src/components/MonComposant.tsx

# Importer dans Dashboard.tsx
import MonComposant from './MonComposant';
```

## 📚 Documentation Complète

- `README.md` - Vue d'ensemble
- `docs/INSTALL.md` - Installation détaillée
- `docs/API.md` - Référence API
- `docs/ROADMAP.md` - Feuille de route
- `CONFIG.md` - Configuration globale

## 🆘 Support Rapide

```bash
# Voir les logs du backend
cd backend && python app.py

# Voir les logs du frontend
cd frontend && npm start

# Utiliser les DevTools du navigateur (F12)
```

---

**Estimé**: 15-20 minutes pour un démarrage complet ⚡

Bon développement! 🚀
