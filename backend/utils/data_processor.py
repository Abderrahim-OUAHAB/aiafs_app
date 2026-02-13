"""
Utilitaires de traitement des données
"""
import numpy as np
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class DataProcessor:
    """Classe pour traiter et préparer les données"""
    
    @staticmethod
    def calculate_trend(levels: List[float]) -> Tuple[str, float]:
        """
        Calcule la tendance des niveaux d'eau
        
        Args:
            levels: Liste des niveaux d'eau
            
        Returns:
            Tuple: (direction, percentage_change)
            - direction: "rising", "falling", "stable"
            - percentage: % de changement
        """
        if len(levels) < 2:
            return "stable", 0.0
        
        old_level = levels[0]
        new_level = levels[-1]
        
        if old_level == 0:
            return "stable", 0.0
        
        change_percent = ((new_level - old_level) / old_level) * 100
        
        if change_percent > 2:
            direction = "rising"
        elif change_percent < -2:
            direction = "falling"
        else:
            direction = "stable"
        
        return direction, round(change_percent, 2)
    
    @staticmethod
    def calculate_rate_of_change(levels: List[float], time_hours: float = 1.0) -> float:
        """
        Calcule la vitesse de changement du niveau (m/h)
        
        Args:
            levels: Liste des niveaux d'eau
            time_hours: Intervalle de temps en heures
            
        Returns:
            Vitesse en m/h
        """
        if len(levels) < 2:
            return 0.0
        
        # Utiliser la dérivée sur les derniers points
        recent_change = levels[-1] - levels[-2]
        rate = recent_change / time_hours
        
        return round(rate, 4)
    
    @staticmethod
    def estimate_peak_time(
        current_level: float,
        predicted_levels: List[float],
        threshold_alert: float = 3.8
    ) -> Optional[int]:
        """
        Estime le temps avant le pic de crue
        
        Args:
            current_level: Niveau actuel
            predicted_levels: Niveaux prédits pour les heures suivantes
            threshold_alert: Seuil d'alerte
            
        Returns:
            Nombre d'heures avant le pic, ou None
        """
        if not predicted_levels or current_level >= max(predicted_levels):
            return None  # Pic déjà atteint
        
        # Trouver le pic
        peak_level = max(predicted_levels)
        peak_hour = predicted_levels.index(peak_level) + 1
        
        return peak_hour
    
    @staticmethod
    def format_time_until_peak(hours: Optional[int]) -> Optional[str]:
        """
        Formate le temps avant le pic de façon lisible
        
        Args:
            hours: Nombre d'heures
            
        Returns:
            String formaté ex: "dans 2h30"
        """
        if hours is None:
            return None
        
        h = hours // 1
        m = int((hours % 1) * 60)
        
        if h == 0:
            return f"dans {m}min"
        elif m == 0:
            return f"dans {h}h"
        else:
            return f"dans {h}h{m}"
    
    @staticmethod
    def normalize_data(data: List[float], method: str = "minmax") -> List[float]:
        """
        Normalise les données pour le modèle ML
        
        Args:
            data: Liste de valeurs
            method: "minmax" ou "zscore"
            
        Returns:
            Données normalisées
        """
        data = np.array(data)
        
        if method == "minmax":
            min_val = np.min(data)
            max_val = np.max(data)
            if max_val - min_val == 0:
                return [0] * len(data)
            return ((data - min_val) / (max_val - min_val)).tolist()
        
        elif method == "zscore":
            mean = np.mean(data)
            std = np.std(data)
            if std == 0:
                return [0] * len(data)
            return ((data - mean) / std).tolist()
        
        return data.tolist()
    
    @staticmethod
    def smooth_data(data: List[float], window_size: int = 3) -> List[float]:
        """
        Lisse les données avec une moyenne mobile
        
        Args:
            data: Liste de valeurs
            window_size: Taille de la fenêtre
            
        Returns:
            Données lissées
        """
        if len(data) < window_size:
            return data
        
        smoothed = []
        for i in range(len(data)):
            start = max(0, i - window_size // 2)
            end = min(len(data), i + window_size // 2 + 1)
            smoothed.append(np.mean(data[start:end]))
        
        return smoothed
    
    @staticmethod
    def prepare_features_for_ml(
        level_history: List[float],
        flow_history: Optional[List[float]] = None,
        rainfall_history: Optional[List[float]] = None
    ) -> dict:
        """
        Prépare les features pour le modèle ML
        
        Args:
            level_history: Historique des niveaux
            flow_history: Historique du débit (optionnel)
            rainfall_history: Historique de la pluie (optionnel)
            
        Returns:
            Dictionnaire de features
        """
        features = {
            "current_level": level_history[-1] if level_history else 0,
            "mean_level_24h": np.mean(level_history) if level_history else 0,
            "max_level_24h": np.max(level_history) if level_history else 0,
            "min_level_24h": np.min(level_history) if level_history else 0,
            "std_level_24h": np.std(level_history) if level_history else 0,
        }
        
        if flow_history:
            features.update({
                "current_flow": flow_history[-1],
                "mean_flow_24h": np.mean(flow_history),
            })
        
        if rainfall_history:
            features.update({
                "rainfall_24h": np.sum(rainfall_history),
                "mean_rainfall_24h": np.mean(rainfall_history),
            })
        
        return features


def get_status_level(level: float, thresholds: dict) -> str:
    """
    Détermine l'état basé sur le niveau d'eau
    
    Args:
        level: Niveau d'eau en mètres
        thresholds: Dictionnaire des seuils
        
    Returns:
        Status: "normal", "vigilance", "alert"
    """
    if level < thresholds.get("normal", 2.0):
        return "normal"
    elif level < thresholds.get("vigilance", 3.0):
        return "vigilance"
    else:
        return "alert"


def get_status_color(status: str) -> str:
    """
    Retourne la couleur correspondant au statut
    
    Args:
        status: "normal", "vigilance", "alert"
        
    Returns:
        Code couleur hex
    """
    colors = {
        "normal": "#22C55E",      # green
        "vigilance": "#F97316",   # orange
        "alert": "#DC2626"        # red
    }
    return colors.get(status, "#6B7280")  # gray par défaut


def get_status_symbol(status: str) -> str:
    """
    Retourne le symbole correspondant au statut
    
    Args:
        status: "normal", "vigilance", "alert"
        
    Returns:
        Symbole
    """
    symbols = {
        "normal": "🟢",
        "vigilance": "🟠",
        "alert": "🔴"
    }
    return symbols.get(status, "⚪")
