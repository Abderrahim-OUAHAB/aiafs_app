📦 AIAFS Monitor - Structure Complète du Projet

```
aiafs-monitor/                          # Racine du projet
│
├── 📄 README.md                        # Vue d'ensemble et présentation
├── 📄 CONFIG.md                        # Configuration globale
├── 📄 QUICKSTART.md                    # Guide démarrage rapide (LIRE EN PREMIER!)
│
├── 🔧 Backend (Cerveau de l'App)
│   └── backend/
│       ├── app.py                      # ⭐ Point d'entrée FastAPI
│       ├── config.py                   # Configuration (seuils, bd, etc)
│       ├── database.py                 # ORM SQLAlchemy + PostgreSQL
│       ├── schemas.py                  # Validation Pydantic
│       │
│       ├── ml/                         # Module Machine Learning
│       │   ├── predictor.py            # Classe Random Forest
│       │   ├── models/
│       │   │   └── random_forest_model.pkl  # Modèle ML (généré)
│       │   └── __init__.py
│       │
│       ├── routes/                     # Endpoints API
│       │   ├── __init__.py
│       │   ├── data.py                 # Endpoints /api/data/*
│       │   ├── predictions.py          # Endpoints /api/predictions/*
│       │   ├── kpis.py                 # Endpoints /api/kpis/*
│       │   └── alerts.py               # Endpoints /api/alerts/*
│       │
│       ├── utils/                      # Utilitaires
│       │   ├── __init__.py
│       │   └── data_processor.py       # Traitement + normalisation
│       │
│       ├── requirements.txt            # Dépendances pip
│       ├── .env.example                # Variables d'env exemple
│       ├── .env                        # Variables d'env (créer depuis example)
│       └── .gitignore
│
├── 🎨 Frontend (Visage de l'App)
│   └── frontend/
│       ├── src/
│       │   ├── 🚀 index.tsx            # Point d'entrée React
│       │   ├── App.tsx                 # Composant racine
│       │   │
│       │   ├── components/             # Composants React
│       │   │   ├── Header.tsx          # En-tête avec titre
│       │   │   ├── Dashboard.tsx       # Tableau principal
│       │   │   ├── Map.tsx             # Carte Leaflet
│       │   │   ├── Hydrograph.tsx      # Graphique Recharts
│       │   │   ├── KPIs.tsx            # Indicateurs clés
│       │   │   └── AlertBanner.tsx     # Barre d'alerte
│       │   │
│       │   ├── services/
│       │   │   └── apiClient.ts        # Client HTTP Axios
│       │   │
│       │   ├── types/
│       │   │   └── index.ts            # Types TypeScript
│       │   │
│       │   └── styles/
│       │       ├── index.css           # Styles globaux
│       │       └── tailwind.css        # Tailwind imports
│       │
│       ├── public/
│       │   └── index.html              # HTML template
│       │
│       ├── package.json                # Dépendances npm + scripts
│       ├── tsconfig.json               # Config TypeScript
│       ├── tailwind.config.js          # Config Tailwind
│       ├── postcss.config.js           # Config PostCSS
│       ├── README.md
│       └── .gitignore
│
├── 📚 Documentation
│   └── docs/
│       ├── INSTALL.md                  # Guide installation détaillée
│       ├── API.md                      # Référence API complète
│       └── ROADMAP.md                  # Feuille de route Phase 2+
│
├── 🛠️ Scripts Utilitaires
│   ├── create_demo_model.py            # Générer modèle ML démo
│   ├── insert_demo_data.py             # Charger données fictives
│   ├── start.sh                        # Démarrage Linux/Mac
│   └── start.bat                       # Démarrage Windows
│
└── .gitignore                          # Ignorer fichiers Git
```

---

## 🎯 Fichiers Clés à Connaître

### À LIRE EN PREMIER
1. **QUICKSTART.md** (ce dossier) - Guide rapide 15min
2. **README.md** - Présentation générale

### Pour Développer
3. **backend/app.py** - Modifier l'API
4. **frontend/src/App.tsx** - Modifier l'interface
5. **backend/config.py** - Changer les paramètres

### Pour Installer/Configurer
6. **docs/INSTALL.md** - Installation complète
7. **backend/.env** - Variables d'environnement
8. **backend/config.py** - Configuration globale

### Pour Déployer
9. **docs/ROADMAP.md** - Phase 2 (production)
10. **create_demo_model.py** - Générer le modèle ML

---

## 📊 Flux de Données

```
PostgreSQL (Données historiques)
        ↓
backend/ml/predictor.py (Random Forest)
        ↓
FastAPI (@routes/*)
        ↓
React (@frontend/services/apiClient.ts)
        ↓
Components (@frontend/components/*)
        ↓
Browser (http://localhost:3000)
```

---

## 🔄 Workflow de Développement

### Ajouter un nouvel endpoint API
1. Créer la route dans `backend/routes/*.py`
2. Ajouter le schéma dans `backend/schemas.py`
3. Inclure le router dans `backend/app.py`
4. Appeler depuis `frontend/services/apiClient.ts`
5. Utiliser dans composant React

### Ajouter un nouveau composant React
1. Créer le fichier `frontend/src/components/NomComposant.tsx`
2. Importer dans `Dashboard.tsx`
3. Utiliser `apiClient` pour récupérer les données
4. Styler avec Tailwind CSS

### Modifier les seuils
- Éditer `backend/config.py`
- Relancer le backend
- Le frontend se met à jour automatiquement

---

## 📱 Endpoints Principaux

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `GET /` | - | Info API |
| `GET /health` | - | Vérifier l'API |
| `GET /api/dashboard` | - | **Endpoint complet** |
| `GET /api/data/current` | - | Niveau actuel |
| `GET /api/data/historical` | - | Historique 24h |
| `GET /api/predictions/5hours` | - | Prédictions ML |
| `GET /api/kpis` | - | Indicateurs |
| `GET /api/alerts` | - | Alertes |

Voir **docs/API.md** pour la liste complète.

---

## 🎓 Architecture Expliée

### Qu'est-ce qui se passe au démarrage?

1. **Backend démarre** (`python app.py`)
   - Connexion PostgreSQL initialisée
   - Modèle ML chargé (`random_forest_model.pkl`)
   - Serveur FastAPI ouvert sur :8000
   - Prêt à recevoir les requêtes

2. **Frontend démarre** (`npm start`)
   - Page React compilée
   - Client HTTP configuré sur http://localhost:8000
   - Tableau de bord rendu
   - Récupère les données toutes les 5 minutes

3. **Dashboard s'affiche**
   - Carte de la Liane
   - Courbes historiques + prédictions
   - Indicateurs (tendance, KPIs)
   - Alertes si dépassement seuil

### Quand un niveau dépasse 3.8m?

1. PostgreSQL détecte le seuil
2. FastAPI crée une alerte
3. React affiche un bandeau rouge
4. Animation pulse attire l'attention

---

## 🚀 Prochaines Étapes

### Après avoir testé en démo (Phase 2)
- [ ] Intégrer les vraies données Hub'Eau
- [ ] Entraîner le modèle ML sur vos données
- [ ] Ajouter l'authentification JWT
- [ ] Déployer sur serveur (Docker)

---

## 💡 Astuces Développement

```bash
# Relancer backend sans perdre les données
# (Ctrl+C puis python app.py)

# Vider la base pour rejouer démo
psql -U user -d aiafs_db -c "DELETE FROM water_level_data;"

# Recharger les données démo
python insert_demo_data.py

# Modifier un composant React
# (Sauvegarde = rechargement auto du navigateur)

# Déboguer l'API
# Ouvrir http://localhost:8000/api/docs
# Tester les endpoints directement
```

---

## 📞 Besoin d'Aide?

1. **Démarrage?** → Consulter `QUICKSTART.md` (📄 ce fichier)
2. **Installation?** → Voir `docs/INSTALL.md`
3. **API?** → Consulter `docs/API.md`
4. **Logs?** → Regarder la console (backend/frontend)
5. **TypeScript?** → Vérifier `frontend/src/types/index.ts`

---

**Vous êtes prêt! Lance QUICKSTART.md maintenant** 🚀
