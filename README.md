# AIAFS Monitor

Tableau de bord de surveillance et de prévision des crues pour la station de la
Liane à Boulogne-sur-Mer. Le projet associe une API FastAPI, une interface
React/TypeScript, PostgreSQL et un modèle Random Forest de démonstration.

> [!IMPORTANT]
> AIAFS Monitor est un prototype pédagogique alimenté par des données locales ou
> synthétiques. Il ne remplace pas un service officiel de vigilance et ne doit
> pas être utilisé pour prendre des décisions de sécurité civile.

## Fonctionnalités vérifiées

- niveau d'eau courant, minimum et maximum sur 24 heures ;
- tendance et vitesse d'évolution du niveau ;
- carte OpenStreetMap centrée sur la station surveillée ;
- hydrogramme combinant historique et prévisions sur cinq heures ;
- seuils visuels `normal`, `vigilance` et `alerte` ;
- affichage et gestion d'alertes via l'API ;
- documentation OpenAPI interactive ;
- scripts de génération de données et d'un modèle ML de démonstration ;
- rafraîchissement automatique du tableau de bord toutes les cinq minutes.

## Architecture

```mermaid
flowchart LR
    UI["React + TypeScript<br/>:3000"] --> API["FastAPI<br/>:8000"]
    API --> DB["PostgreSQL<br/>:5432"]
    API --> PRED["Prédicteur de crue"]
    MODEL["Modèle Random Forest<br/>généré localement"] --> PRED
    DEMO["insert_demo_data.py"] --> DB
```

| Élément | Emplacement | Rôle |
| --- | --- | --- |
| API | `backend/` | Routes FastAPI, persistance et prédictions |
| Interface | `frontend/` | Tableau de bord React |
| Données de démonstration | `insert_demo_data.py` | Génère sept jours de mesures synthétiques |
| Modèle de démonstration | `create_demo_model.py` | Entraîne et sauvegarde un Random Forest local |
| Documentation | `docs/` | Installation, API et feuille de route |

## Prérequis

- Python 3.9 à 3.11 recommandé pour les versions épinglées dans
  `backend/requirements.txt` ;
- Node.js 16 ou version ultérieure et npm ;
- PostgreSQL 12 ou version ultérieure.

## Installation

### 1. Backend

Depuis la racine du dépôt :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

Sous macOS ou Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Créez ensuite une base PostgreSQL et un utilisateur dédiés, puis définissez les
variables de connexion dans le terminal qui lancera l'API.

Sous PowerShell :

```powershell
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"
$env:DB_NAME = "aiafs_db"
$env:DB_USER = "<utilisateur>"
$env:DB_PASSWORD = "<mot-de-passe>"
$env:DEBUG = "true"
```

Sous macOS ou Linux :

```bash
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="aiafs_db"
export DB_USER="<utilisateur>"
export DB_PASSWORD="<mot-de-passe>"
export DEBUG="true"
```

Le fichier `backend/.env.example` recense ces paramètres. Le code actuel lit les
variables du processus avec `os.getenv` : copier ce fichier vers `.env` ne
suffit pas, car il n'est pas chargé automatiquement.

### 2. Données et modèle de démonstration

Les tables sont créées au démarrage de l'API. Pour préparer les ressources de
démonstration depuis la racine du dépôt :

```bash
python create_demo_model.py
python insert_demo_data.py
```

Ces scripts utilisent des données synthétiques ; ils n'importent pas de mesures
depuis une source hydrologique externe.

### 3. Frontend

Le dépôt ne contient pas de fichier `package-lock.json`, utilisez donc
`npm install` avec la résolution historique des peer dependencies. Cette option
est nécessaire à cause du conflit actuel entre TypeScript 5 et
`react-scripts` 5 :

```bash
cd frontend
npm install --legacy-peer-deps
```

## Démarrage

Lancez l'API depuis son dossier afin que le chemin relatif du modèle soit
résolu correctement :

```bash
cd backend
python app.py
```

L'API est disponible sur `http://localhost:8000` et sa documentation interactive
sur `http://localhost:8000/api/docs`.

Dans un second terminal :

```bash
cd frontend
npm start
```

Le tableau de bord est disponible sur `http://localhost:3000`. Son client HTTP
cible actuellement `http://localhost:8000`.

Après l'installation des dépendances et la configuration de PostgreSQL, les
scripts `start.bat` et `start.sh` peuvent également lancer les deux services.

## API principale

| Méthode | Route | Description |
| --- | --- | --- |
| `GET` | `/health` | État de l'API |
| `GET` | `/api/dashboard` | Données agrégées du tableau de bord |
| `GET` | `/api/data/current` | Dernière mesure disponible |
| `GET` | `/api/data/historical` | Historique, limité à 168 heures |
| `GET` | `/api/data/statistics` | Statistiques sur une période |
| `POST` | `/api/data/add-measurement` | Ajout manuel d'une mesure |
| `GET` | `/api/predictions/5hours` | Prévisions récursives sur cinq heures |
| `GET` | `/api/predictions/next-hour` | Prévision de l'heure suivante |
| `GET` | `/api/kpis` | Indicateurs principaux |
| `GET` | `/api/alerts` | Alertes actives |
| `POST` | `/api/alerts/trigger` | Création manuelle d'une alerte |
| `POST` | `/api/alerts/resolve/{alert_id}` | Résolution d'une alerte |

FastAPI expose la liste complète et les paramètres exacts dans
`/api/docs`.

## Arborescence

```text
.
├── backend/
│   ├── ml/
│   ├── routes/
│   ├── utils/
│   └── app.py
├── docs/
├── frontend/
│   └── src/
├── create_demo_model.py
├── insert_demo_data.py
├── start.bat
└── start.sh
```

## Limites connues

- aucune ingestion de données hydrologiques externes n'est implémentée ;
- l'API ne comporte actuellement aucune authentification, y compris pour les
  routes d'écriture ;
- certaines valeurs de connexion de développement sont encore définies par
  défaut dans le code : fournissez toujours vos propres variables
  d'environnement et n'utilisez pas ces valeurs en production ;
- le script d'entraînement produit un modèle à cinq caractéristiques, alors que
  le prédicteur prépare actuellement sept valeurs : cette intégration doit être
  réalignée avant de considérer les prévisions ML comme validées ;
- la réponse de secours du tableau de bord utilise des clés de carte
  incompatibles avec le type attendu par le frontend ;
- sans fichier de verrouillage, l'installation frontend n'est pas reproductible.
  Dans l'environnement de validation Node.js 24/npm 11, le build reste bloqué
  par une incompatibilité `ajv`/`ajv-keywords` après la résolution du conflit
  TypeScript ;
- aucun test automatisé n'est fourni ;
- certains documents secondaires décrivent encore des éléments prévus mais non
  implémentés, notamment JWT et Docker.

## Licence

Aucun fichier de licence n'est actuellement fourni. Le code reste donc soumis
aux droits d'auteur de ses contributeurs jusqu'à l'ajout d'une licence
explicite.
