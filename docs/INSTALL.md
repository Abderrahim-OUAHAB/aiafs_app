# Guide d'Installation et Configuration - AIAFS Monitor V1.0

## Prérequis Système

- **Python 3.9+** (pour le backend)
- **Node.js 16+** et npm (pour le frontend)
- **PostgreSQL 12+** (base de données)
- **Git**

## 1. Installation de la Base de Données PostgreSQL

### Windows

1. Télécharger PostgreSQL depuis [postgresql.org](https://www.postgresql.org/download/windows/)
2. Exécuter l'installateur
3. Définir un mot de passe pour l'utilisateur `postgres`
4. Prendre note du port (défaut: 5432)

### Création de la base de données

```bash
# Se connecter à psql
psql -U postgres

# Créer la base
CREATE DATABASE aiafs_db;

# Créer l'utilisateur
CREATE USER "user" WITH PASSWORD 'root';

# Donner les permissions
GRANT ALL PRIVILEGES ON DATABASE aiafs_db TO "user";

# Quitter
\q
```

## 2. Configuration du Backend FastAPI

### Installation des dépendances

```bash
cd backend
pip install -r requirements.txt
```

### Configuration

1. Copier `.env.example` vers `.env` (si nécessaire)
2. Adapter les valeurs PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=aiafs_db
DB_USER=user
DB_PASSWORD=root
```

### Initialiser la base de données

```bash
# Dans le dossier backend
python -c "from database import init_db; init_db()"
```

### Démarrer l'API

```bash
python app.py
```

L'API sera disponible sur: **http://localhost:8000**
Documentation interactive: **http://localhost:8000/api/docs**

## 3. Configuration du Frontend React

### Installation des dépendances

```bash
cd frontend
npm install
```

### Démarrage du serveur développement

```bash
npm start
```

L'application sera disponible sur: **http://localhost:3000**

## 4. Charger les Données de Démonstration

Vous pouvez charger des données de test dans la base:

```python
# Dans le dossier backend, créer un script insert_demo_data.py
from datetime import datetime, timedelta
from database import SessionLocal, WaterLevelData
import random

db = SessionLocal()
current_time = datetime.utcnow()

for i in range(144):  # 6 jours d'historique
    time = current_time - timedelta(hours=144-i)
    # Simuler une montée progressive des eaux
    level = 2.0 + (i/144) * 1.5 + random.gauss(0, 0.1)
    
    measurement = WaterLevelData(
        timestamp=time,
        level_meters=max(0.5, min(5.0, level)),
        source="demo",
        flow_rate=level * 10,
        rainfall_mm=random.uniform(0, 5)
    )
    db.add(measurement)

db.commit()
print("✓ Données de démonstration chargées")
```

Lancer le script:
```bash
python insert_demo_data.py
```

## 5. Intégrer votre Modèle Random Forest

Placer votre modèle `.pkl` dans: `backend/ml/models/random_forest_model.pkl`

Le chemin est défini dans `backend/config.py` :
```python
MODEL_PATH: str = "ml/models/random_forest_model.pkl"
```

L'application utilisera automatiquement votre modèle au démarrage.

## 6. Architecture des Seuils

Les seuils sont configurables dans `backend/config.py` :

```python
THRESHOLD_NORMAL = 2.0      # < 2m = Normal
THRESHOLD_VIGILANCE = 3.0   # 2-3m = Vigilance
THRESHOLD_ALERT = 3.8       # > 3.8m = Alerte
```

Modifier ces valeurs selon votre station.

## 7. Vérification de l'Installation

### Backend

```bash
curl http://localhost:8000/health
# Réponse: {"status": "healthy", "timestamp": "..."}
```

### Frontend

Ouvrir http://localhost:3000 dans le navigateur.

## 8. Logs et Débogage

### Backend
Les logs s'affichent dans la console FastAPI:
- `✓` = Succès
- `⚠` = Attention
- `✗` = Erreur

### Frontend
Ouvrir la console du navigateur (F12) pour les logs JavaScript.

## 9. Production

### Déploiement Backend

```bash
# Utiliser gunicorn + uvicorn
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app --bind 0.0.0.0:8000
```

### Déploiement Frontend

```bash
npm run build
# Les fichiers optimisés sont dans le dossier 'build/'
```

## 10. Troubleshooting

### Erreur: "Connexion PostgreSQL refusée"
- Vérifier que PostgreSQL est démarré
- Vérifier les credentials dans `.env`
- Vérifier que la base `aiafs_db` existe

### Erreur: "Port 8000 déjà utilisé"
```bash
# Changer le port dans app.py ou utiliser un autre port:
python -c "from app import app; import uvicorn; uvicorn.run(app, host='0.0.0.0', port=8001)"
```

### Erreur: "npm start ne fonctionne pas"
```bash
# Nettoyer le cache
rm -rf node_modules package-lock.json
npm install
npm start
```

## 11. Commandes Utiles

### Backend
```bash
# Créer les tables manuellement
python -c "from database import init_db; init_db()"

# Tester l'API
curl -X GET http://localhost:8000/api/dashboard

# Voir tous les endpoints
curl http://localhost:8000/api/docs
```

### Frontend
```bash
# Build de production
npm run build

# Tester
npm test

# Éjecter la configuration (non recommandé)
npm eject
```

## Support

Pour plus d'informations:
- Documentation API: http://localhost:8000/api/docs
- README Principal: ../README.md

---
**Version**: 1.0.0  
**Date**: 2026-02-13
