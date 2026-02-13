"""
Script pour insérer des données de démonstration dans la base PostgreSQL
Permet de tester l'application sans données réelles de Hub'Eau
"""
import sys
sys.path.insert(0, 'backend')

from datetime import datetime, timedelta
from database import SessionLocal, WaterLevelData, init_db
import random
import numpy as np

def insert_demo_data():
    """Insère 7 jours de données simulées"""
    
    # Initialiser la base
    init_db()
    
    db = SessionLocal()
    current_time = datetime.utcnow()
    
    # Générer une courbe réaliste
    hours = 168  # 7 jours
    data = []
    
    # Simulation d'une crue : montée progressive puis baisse
    for i in range(hours):
        time = current_time - timedelta(hours=hours - i)
        
        # Créer une courbe d'eau en cloche (crue)
        # Montée les 3 premiers jours, pic le jour 4, baisse après
        progress = i / hours  # 0 à 1
        
        # Fonction en cloche
        bell = np.exp(-((progress - 0.5) ** 2) / 0.08)  # Peak au jour 3.5
        
        # Niveau de base + pic de crue + bruit
        level = 1.8 + bell * 1.2 + random.gauss(0, 0.05)
        level = max(0.5, min(5.0, level))  # Limiter entre 0.5 et 5m
        
        # Débit proportionnel au niveau
        flow_rate = 15 + level * 8  # 15-55 m³/s
        
        # Pluie aléatoire (avant et pendant la crue)
        rain = random.uniform(0, 2) if progress < 0.5 else random.uniform(0, 0.5)
        
        measurement = WaterLevelData(
            timestamp=time,
            level_meters=round(level, 3),
            flow_rate=round(flow_rate, 2),
            rainfall_mm=round(rain, 2),
            source="demo"
        )
        
        data.append(measurement)
        db.add(measurement)
    
    # Valider l'insertion
    db.commit()
    
    print("=" * 60)
    print("✓ Données de démonstration insérées avec succès")
    print("=" * 60)
    print(f"Points de données : {len(data)}")
    print(f"Période : {data[0].timestamp} → {data[-1].timestamp}")
    print(f"Niveau min : {min(d.level_meters for d in data):.2f}m")
    print(f"Niveau max : {max(d.level_meters for d in data):.2f}m")
    print(f"Niveau moyen : {np.mean([d.level_meters for d in data]):.2f}m")
    print("=" * 60)
    
    db.close()

if __name__ == "__main__":
    try:
        insert_demo_data()
    except Exception as e:
        print(f"❌ Erreur : {e}")
        sys.exit(1)
