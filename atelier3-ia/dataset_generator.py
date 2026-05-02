"""
ATELIER 3 - GÉNÉRATION ET GESTION DE DATASET AGRICOLE
=====================================================

Ce module génère un dataset réaliste de conditions agricoles
incluant:
- Température, humidité, luminosité (capteurs)
- pH du sol
- Rendement agricole (target variable)
- Nécessité d'irrigation (classification)

Dataset: 1000 enregistrements avec conditions réalistes
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

class AgriculturalDatasetGenerator:
    """Génère un dataset réaliste pour agriculture de précision"""
    
    def __init__(self, n_samples=1000, seed=42):
        self.n_samples = n_samples
        np.random.seed(seed)
        self.df = None
        
    def generate_environmental_data(self):
        """Génère des données environnementales réalistes"""
        print("[*] Génération des données environnementales...")
        
        # Température (15-35°C) - optimale pour maïs: 20-25°C
        temperature = np.random.normal(loc=22, scale=6, size=self.n_samples)
        temperature = np.clip(temperature, 5, 40)
        
        # Humidité (30-90%) - optimale: 60-80%
        humidity = np.random.normal(loc=65, scale=15, size=self.n_samples)
        humidity = np.clip(humidity, 20, 95)
        
        # Luminosité (0-1000 µmol/m²/s) - optimale pour maïs: 400-1000
        light_intensity = np.random.uniform(100, 1000, size=self.n_samples)
        
        # pH du sol (5.5-8.5) - optimal: 6.0-7.5
        ph = np.random.normal(loc=6.8, scale=0.8, size=self.n_samples)
        ph = np.clip(ph, 4.5, 9.0)
        
        # Jours depuis plantation (0-180)
        days_since_planting = np.random.randint(0, 181, self.n_samples)
        
        # Précipitations (0-50mm) par jour
        precipitation = np.random.exponential(scale=5, size=self.n_samples)
        precipitation = np.clip(precipitation, 0, 50)
        
        return {
            'temperature': temperature,
            'humidity': humidity,
            'light_intensity': light_intensity,
            'ph_soil': ph,
            'days_since_planting': days_since_planting,
            'precipitation': precipitation
        }
    
    def generate_target_variables(self, env_data):
        """Génère les variables cibles basées sur les données env"""
        print("[*] Calcul des variables cibles...")
        
        temp = env_data['temperature']
        hum = env_data['humidity']
        light = env_data['light_intensity']
        light = env_data['light_intensity']
        ph = env_data['ph_soil']
        days = env_data['days_since_planting']
        precip = env_data['precipitation']
        
        # Besoin d'irrigation (classification binaire)
        # Irrigation nécessaire si: humidité basse OU conditions sèches
        irrigation_need = np.zeros(self.n_samples, dtype=int)
        # Condition 1: Humidité basse et température modérée/haute
        irrigation_need[(hum < 55) & (temp > 20)] = 1
        # Condition 2: Très basse humidité
        irrigation_need[(hum < 45)] = 1
        # Condition 3: Très haute température
        irrigation_need[(temp > 35) & (hum < 70)] = 1
        # Condition 4: Peu de précipitation ET humidité basse
        irrigation_need[(precip < 5) & (hum < 60)] = 1
        
        # Rendement agricole (kg/hectare) - 3000-10000 kg/ha
        # Dépend de: température, humidité, luminosité, pH, jours
        yield_base = 5000  # Base yield
        
        # Ajustements basés sur conditions
        temp_factor = -100 * (temp - 22) ** 2  # Optimum à 22°C
        humid_factor = 50 * (1 - ((hum - 65) / 40) ** 2)  # Optimum à 65%
        light_factor = 2 * light  # Plus de lumière = plus de rendement
        ph_factor = -500 * (ph - 6.5) ** 2  # Optimum à 6.5
        days_factor = (days / 180) * 3000  # Amélioration progressive
        
        yield_kg = yield_base + temp_factor + humid_factor + light_factor + ph_factor + days_factor
        
        # Ajouter du bruit réaliste
        yield_kg += np.random.normal(0, 300, self.n_samples)
        yield_kg = np.clip(yield_kg, 1000, 12000)
        
        return {
            'irrigation_needed': irrigation_need,
            'yield_kg_per_ha': yield_kg
        }
    
    def generate(self):
        """Génère le dataset complet"""
        print(f"\n{'='*60}")
        print("GÉNÉRATION DU DATASET AGRICOLE")
        print(f"{'='*60}")
        print(f"Nombre d'échantillons: {self.n_samples}")
        
        # Générer les données
        env_data = self.generate_environmental_data()
        targets = self.generate_target_variables(env_data)
        
        # Combiner en DataFrame
        self.df = pd.DataFrame({
            'temperature_C': env_data['temperature'],
            'humidity_percent': env_data['humidity'],
            'light_intensity_umol': env_data['light_intensity'],
            'soil_ph': env_data['ph_soil'],
            'days_since_planting': env_data['days_since_planting'],
            'precipitation_mm': env_data['precipitation'],
            'irrigation_needed': targets['irrigation_needed'],
            'yield_kg_per_ha': targets['yield_kg_per_ha']
        })
        
        # Ajouter timestamp
        start_date = datetime(2023, 4, 1)
        self.df['timestamp'] = [start_date + timedelta(days=int(x)) for x in np.linspace(0, 365, self.n_samples)]
        
        print(f"\n[✓] Dataset généré avec succès!")
        print(f"    Dimensions: {self.df.shape}")
        print(f"\n{self.df.head(10)}")
        print(f"\nStatistiques descriptives:")
        print(self.df.describe())
        
        return self.df
    
    def save(self, filepath='data/dataset_agricole.csv'):
        """Sauvegarde le dataset en CSV"""
        if self.df is None:
            print("[-] Erreur: Générez d'abord le dataset")
            return
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.df.to_csv(filepath, index=False)
        print(f"[✓] Dataset sauvegardé: {filepath}")
        
    def get_statistics(self):
        """Retourne les statistiques du dataset"""
        if self.df is None:
            return None
        return {
            'n_samples': len(self.df),
            'features': self.df.columns.tolist(),
            'irrigation_ratio': self.df['irrigation_needed'].mean(),
            'yield_mean': self.df['yield_kg_per_ha'].mean(),
            'yield_std': self.df['yield_kg_per_ha'].std()
        }


if __name__ == "__main__":
    # Utilisation
    generator = AgriculturalDatasetGenerator(n_samples=1000, seed=42)
    df = generator.generate()
    generator.save('data/dataset_agricole.csv')
    
    stats = generator.get_statistics()
    print(f"\n{'='*60}")
    print("STATISTIQUES DU DATASET")
    print(f"{'='*60}")
    for key, value in stats.items():
        print(f"{key}: {value}")
