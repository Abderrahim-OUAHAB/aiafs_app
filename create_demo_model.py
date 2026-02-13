"""
Script pour entraîner et sauvegarder un modèle Random Forest de démonstration
Cet exemple crée un modèle basique pour les tests
"""
import sys
import os
sys.path.insert(0, 'backend')

import pickle
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import warnings

warnings.filterwarnings('ignore')

def create_demo_model():
    """Crée et entraîne un modèle Random Forest pour les prédictions de crues"""
    
    print("=" * 70)
    print("CRÉATION D'UN MODÈLE RANDOM FOREST DE DÉMONSTRATION")
    print("=" * 70)
    
    # Générer des données d'entraînement synthétiques
    # Features: [current_level, mean_level_24h, max_level_24h, min_level_24h, std_level_24h]
    print("\n🔧 Génération des données synthetiques...")
    
    np.random.seed(42)
    n_samples = 500
    
    # Features
    current_levels = np.random.uniform(1.5, 4.0, n_samples)
    mean_levels = np.random.uniform(1.8, 3.5, n_samples)
    max_levels = np.random.uniform(2.0, 4.5, n_samples)
    min_levels = np.random.uniform(1.0, 3.0, n_samples)
    std_levels = np.random.uniform(0.1, 0.5, n_samples)
    
    X = np.column_stack([
        current_levels,
        mean_levels,
        max_levels,
        min_levels,
        std_levels
    ])
    
    # Target: prédire le niveau à T+1h
    # Logique simple: le niveau T+1h tend vers la moyenne avec une perturbation
    # Si level > mean, il baisse; si level < mean, il monte
    y = (
        current_levels +  # Persistance
        0.3 * (mean_levels - current_levels) +  # Retour à la moyenne
        0.05 * (max_levels - min_levels) +  # Volatilité
        np.random.normal(0, 0.1, n_samples)  # Bruit
    )
    
    # Limiter y entre valeurs réalistes
    y = np.clip(y, 0.5, 5.0)
    
    print(f"✓ {n_samples} échantillons créés")
    print(f"  Features shape: {X.shape}")
    print(f"  Target shape: {y.shape}")
    
    # Split train/test
    print("\n📊 Entraînement du modèle...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Entraîner le modèle
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        verbose=0
    )
    
    model.fit(X_train, y_train)
    
    # Évaluation
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    
    print(f"✓ Modèle entraîné avec succès")
    print(f"  MSE: {mse:.4f}")
    print(f"  RMSE: {rmse:.4f}m")
    print(f"  R²: {r2:.4f}")
    
    # Importance des features
    feature_names = ['current_level', 'mean_level_24h', 'max_level_24h', 'min_level_24h', 'std_level_24h']
    importances = model.feature_importances_
    
    print("\n🎯 Importance des features:")
    for fname, imp in zip(feature_names, importances):
        print(f"  {fname}: {imp:.4f} ({imp*100:.1f}%)")
    
    # Créer le répertoire de destination
    model_dir = 'backend/ml/models'
    os.makedirs(model_dir, exist_ok=True)
    
    # Sauvegarder le modèle
    model_path = os.path.join(model_dir, 'random_forest_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    print(f"\n💾 Modèle sauvegardé: {model_path}")
    
    # Test de chargement
    print("\n✓ Vérification du modèle sauvegardé...")
    with open(model_path, 'rb') as f:
        loaded_model = pickle.load(f)
    
    # Tester une prédiction
    test_input = np.array([[2.5, 2.4, 3.0, 1.9, 0.3]])
    prediction = loaded_model.predict(test_input)[0]
    print(f"  Test prédiction: {prediction:.3f}m")
    
    print("\n" + "=" * 70)
    print("✓ MODÈLE DE DÉMONSTRATION CRÉÉ AVEC SUCCÈS")
    print("=" * 70)
    print(f"\nLe modèle est prêt à être utilisé par l'API")
    print(f"Chemin: {model_path}")
    print(f"Taille: {os.path.getsize(model_path) / 1024:.2f} KB")
    
    return model_path

if __name__ == "__main__":
    try:
        create_demo_model()
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
