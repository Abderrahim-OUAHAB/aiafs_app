"""
Prédicteur simplifié sans dépendances problématiques
Utilise une approche statistique simple pour les prédictions
"""
import pickle
import os
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
import json


class SimplePredictor:
    """Prédicteur simple basé sur des heuristiques"""
    
    def __init__(self):
        self.name = "SimplePredictor"
        self.version = "1.0"
        
    def predict_next_hour(self, features: Dict) -> float:
        """Prédit le niveau pour l'heure suivante"""
        current = features.get('current_level', 2.0)
        mean = features.get('mean_level_24h', 2.0)
        
        # Logique simple: retour progressif à la moyenne
        predicted = current + 0.3 * (mean - current)
        predicted = max(0.5, min(5.0, predicted))
        
        return round(predicted, 2)
    
    def predict_5_hours(self, features: Dict) -> List[Tuple[datetime, float]]:
        """Prédit les 5 prochaines heures"""
        current_time = datetime.utcnow()
        predictions = []
        current_level = features.get('current_level', 2.0)
        mean_level = features.get('mean_level_24h', 2.0)
        
        for hour in range(1, 6):
            # Retour progressif à la moyenne
            predicted = current_level + (hour * 0.15) * (mean_level - current_level)
            predicted = max(0.5, min(5.0, predicted))
            
            timestamp = current_time + timedelta(hours=hour)
            predictions.append((timestamp, round(predicted, 2)))
            
        return predictions


# Créer et sauvegarder le modèle
def create_simple_model():
    """Crée et sauvegarde le modèle simple"""
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    
    model = SimplePredictor()
    
    # Sauvegarder
    model_path = os.path.join(os.path.dirname(__file__), 'simple_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    print(f"✓ Modèle créé: {model_path}")
    return model_path


if __name__ == "__main__":
    create_simple_model()
