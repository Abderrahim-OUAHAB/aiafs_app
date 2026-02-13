"""
Module de prédiction ML pour les crues
Utilise un modèle Random Forest pré-entraîné
"""
import pickle
import numpy as np
from typing import List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class FloodPredictor:
    """
    Classe pour charger et utiliser le modèle Random Forest
    """
    
    def __init__(self, model_path: str):
        """
        Initialise le prédicteur
        
        Args:
            model_path: Chemin vers le fichier .pkl du modèle
        """
        self.model_path = model_path
        self.model = None
        self.feature_names = None
        self.load_model()
    
    def load_model(self) -> bool:
        """
        Charge le modèle Random Forest depuis le fichier .pkl
        
        Returns:
            True si chargement réussi, False sinon
        """
        try:
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            logger.info(f"✓ Modèle chargé depuis {self.model_path}")
            return True
        except FileNotFoundError:
            logger.warning(f"⚠ Fichier modèle non trouvé: {self.model_path}")
            logger.warning("⚠ Utilisation du mode DEMO (prédictions simulées)")
            return False
        except Exception as e:
            logger.error(f"✗ Erreur lors du chargement du modèle: {e}")
            return False
    
    def predict_next_hour(self, features: dict) -> float:
        """
        Prédit le niveau d'eau pour l'heure suivante (T+1h)
        
        Args:
            features: Dictionnaire de features (voir data_processor.py)
                     Doit contenir au minimum:
                     - current_level
                     - mean_level_24h
                     - max_level_24h
                     - min_level_24h
                     - std_level_24h
        
        Returns:
            Niveau d'eau prédit pour T+1h
        """
        if self.model is None:
            # Mode DEMO: retourner une prédiction simulée
            return self._get_demo_prediction(features)
        
        try:
            # Préparer les features dans le bon ordre
            X = self._prepare_features(features)
            
            # Faire la prédiction
            prediction = self.model.predict(X)[0]
            
            # S'assurer que la prédiction est réaliste (entre 0 et 5m)
            prediction = max(0, min(5.0, prediction))
            
            return round(prediction, 2)
        
        except Exception as e:
            logger.error(f"✗ Erreur lors de la prédiction: {e}")
            return features.get('current_level', 1.5)  # Retourner le niveau actuel si erreur
    
    def predict_5_hours_recursive(
        self,
        current_level: float,
        features_history: List[dict]
    ) -> List[Tuple[datetime, float]]:
        """
        Prédit les 5 prochaines heures avec prédictions récursives
        T+1h: Prédiction à partir d'aujourd'hui
        T+2h: Prédiction à partir de la prédiction T+1h
        T+3h: Etc...
        
        Args:
            current_level: Niveau actuel
            features_history: Historique des features pour les dernières 24h
        
        Returns:
            Liste de tuples (timestamp_prédit, niveau_prédit)
        """
        predictions = []
        current_time = datetime.utcnow()
        current_features = {
            'current_level': current_level,
            'mean_level_24h': np.mean([f['current_level'] for f in features_history]),
            'max_level_24h': max([f['current_level'] for f in features_history]),
            'min_level_24h': min([f['current_level'] for f in features_history]),
            'std_level_24h': np.std([f['current_level'] for f in features_history]),
        }
        
        for hour in range(1, 6):
            # Prédire l'heure suivante
            predicted_level = self.predict_next_hour(current_features)
            predicted_time = current_time + timedelta(hours=hour)
            
            predictions.append((predicted_time, predicted_level))
            
            # Mettre à jour les features avec la dernière prédiction
            # pour la prédiction récursive
            current_features['current_level'] = predicted_level
            # Simuler une mise à jour de l'historique avec la nouvelle prédiction
            features_history.append({'current_level': predicted_level})
            if len(features_history) > 24:
                features_history.pop(0)
            
            current_features['mean_level_24h'] = np.mean([f['current_level'] for f in features_history])
            current_features['max_level_24h'] = max([f['current_level'] for f in features_history])
            current_features['min_level_24h'] = min([f['current_level'] for f in features_history])
            current_features['std_level_24h'] = np.std([f['current_level'] for f in features_history])
        
        return predictions
    
    def get_prediction_confidence(self, features: dict) -> float:
        """
        Estime la confiance de la prédiction (0-1)
        Basée sur la variance des données historiques
        
        Args:
            features: Dictionnaire de features
        
        Returns:
            Score de confiance 0-1
        """
        # Si std est faible, haute confiance (données stables)
        # Si std est importante, basse confiance (données volatiles)
        std = features.get('std_level_24h', 0)
        confidence = 1 / (1 + std)  # Fonction logistique
        return round(max(0, min(1, confidence)), 2)
    
    def _prepare_features(self, features: dict) -> np.ndarray:
        """
        Prépare les features au format attendu par le modèle
        
        Args:
            features: Dictionnaire de features
        
        Returns:
            Array numpy formaté pour le modèle
        """
        # Ordre des features attendues par le modèle
        feature_order = [
            'current_level',
            'mean_level_24h',
            'max_level_24h',
            'min_level_24h',
            'std_level_24h',
            'current_flow',  # Optionnel
            'rainfall_24h',  # Optionnel
        ]
        
        X = []
        for fname in feature_order:
            value = features.get(fname, 0)
            X.append(value)
        
        return np.array([X])  # Shape: (1, n_features)
    
    def _get_demo_prediction(self, features: dict) -> float:
        """
        Retourne une prédiction simulée en mode DEMO
        Basée sur une trajectoire simple
        
        Args:
            features: Dictionnaire de features
        
        Returns:
            Niveau prédit
        """
        current = features.get('current_level', 2.0)
        
        # Simulation d'une montée progressive des eaux
        # Cette prédiction augmente légèrement si le niveau monte
        rate = features.get('rate_of_change', 0.05)
        
        # Ajouter une variation aléatoire petite
        noise = np.random.normal(0, 0.05)
        
        next_level = current + rate + noise
        next_level = max(0, min(5.0, next_level))
        
        return round(next_level, 2)


# Instance globale du prédicteur
_predictor: Optional[FloodPredictor] = None


def get_predictor(model_path: str = "ml/models/random_forest_model.pkl") -> FloodPredictor:
    """
    Singleton pour obtenir l'instance du prédicteur
    
    Args:
        model_path: Chemin vers le modèle
    
    Returns:
        Instance de FloodPredictor
    """
    global _predictor
    if _predictor is None:
        _predictor = FloodPredictor(model_path)
    return _predictor


# Créer le dossier des modèles s'il n'existe pas
import os
os.makedirs("ml/models", exist_ok=True)
