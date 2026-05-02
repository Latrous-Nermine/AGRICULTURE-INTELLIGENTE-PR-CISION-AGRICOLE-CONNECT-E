"""
ATELIER 3 - PRÉTRAITEMENT DES DONNÉES
======================================

Nettoyage et normalisation des données:
- Gestion des valeurs manquantes
- Normalisation (StandardScaler)
- Feature engineering
- Train/Test split
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns
import os

class DataPreprocessor:
    """Prétraitement des données agricoles"""
    
    def __init__(self, filepath='data/dataset_agricole.csv'):
        self.filepath = filepath
        self.df = None
        self.df_clean = None
        self.scaler = StandardScaler()
        self.X_train = None
        self.X_test = None
        self.y_train_irrigation = None
        self.y_test_irrigation = None
        self.y_train_yield = None
        self.y_test_yield = None
        
    def load_data(self):
        """Charge le dataset"""
        print(f"[*] Chargement du dataset depuis {self.filepath}...")
        self.df = pd.read_csv(self.filepath)
        print(f"[✓] Dataset chargé: {self.df.shape}")
        return self.df
    
    def analyze_missing_values(self):
        """Analyse les valeurs manquantes"""
        print("\n[*] Analyse des valeurs manquantes...")
        missing = self.df.isnull().sum()
        if missing.sum() == 0:
            print("[✓] Aucune valeur manquante détectée")
        else:
            print(missing[missing > 0])
        return missing
    
    def clean_data(self):
        """Nettoyage basique"""
        print("[*] Nettoyage des données...")
        
        self.df_clean = self.df.copy()
        
        # Supprimer les doublons
        initial_size = len(self.df_clean)
        self.df_clean = self.df_clean.drop_duplicates()
        print(f"    Doublons supprimés: {initial_size - len(self.df_clean)}")
        
        # Gestion des outliers (clip aux percentiles 1-99)
        numeric_cols = self.df_clean.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if col not in ['irrigation_needed']:  # Ne pas modifier les targets
                p1, p99 = self.df_clean[col].quantile([0.01, 0.99])
                self.df_clean[col] = self.df_clean[col].clip(p1, p99)
        
        print("[✓] Nettoyage complété")
        return self.df_clean
    
    def visualize_distributions(self, save_path='data/distributions.png'):
        """Visualise les distributions des features"""
        print("[*] Génération des visualisations...")
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        fig, axes = plt.subplots(3, 2, figsize=(15, 12))
        fig.suptitle('Distribution des Features Agricoles', fontsize=16, fontweight='bold')
        
        features_to_plot = [
            'temperature_C', 'humidity_percent', 'light_intensity_umol',
            'soil_ph', 'precipitation_mm', 'days_since_planting'
        ]
        
        for idx, feature in enumerate(features_to_plot):
            ax = axes[idx // 2, idx % 2]
            self.df_clean[feature].hist(bins=30, ax=ax, color='steelblue', edgecolor='black')
            ax.set_title(f'Distribution - {feature}', fontweight='bold')
            ax.set_xlabel('Valeur')
            ax.set_ylabel('Fréquence')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[✓] Visualisations sauvegardées: {save_path}")
        plt.close()
    
    def visualize_correlations(self, save_path='data/correlation_matrix.png'):
        """Matrice de corrélation"""
        print("[*] Génération de la matrice de corrélation...")
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        # Sélectionner les colonnes numériques (sans timestamp)
        numeric_df = self.df_clean.select_dtypes(include=[np.number])
        
        fig, ax = plt.subplots(figsize=(12, 10))
        corr_matrix = numeric_df.corr()
        
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                    center=0, square=True, ax=ax, cbar_kws={'label': 'Corrélation'})
        ax.set_title('Matrice de Corrélation - Features Agricoles', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[✓] Matrice de corrélation sauvegardée: {save_path}")
        plt.close()
    
    def prepare_features_and_targets(self):
        """Prépare les features et les targets"""
        print("\n[*] Préparation des features et targets...")
        
        # Supprimer la colonne timestamp (non numérique)
        if 'timestamp' in self.df_clean.columns:
            self.df_clean = self.df_clean.drop('timestamp', axis=1)
        
        # Features (tout sauf les targets)
        feature_cols = [col for col in self.df_clean.columns 
                       if col not in ['irrigation_needed', 'yield_kg_per_ha']]
        X = self.df_clean[feature_cols]
        
        # Targets
        y_irrigation = self.df_clean['irrigation_needed']
        y_yield = self.df_clean['yield_kg_per_ha']
        
        print(f"    Features: {feature_cols}")
        print(f"    Dimensions X: {X.shape}")
        print(f"    Distribution irrigation: {y_irrigation.value_counts().to_dict()}")
        
        return X, y_irrigation, y_yield
    
    def normalize_features(self, X):
        """Normalise les features"""
        print("[*] Normalisation des features...")
        
        # Fit sur l'ensemble complet (pour consistency)
        X_normalized = self.scaler.fit_transform(X)
        X_normalized = pd.DataFrame(X_normalized, columns=X.columns)
        
        print("[✓] Features normalisées (StandardScaler)")
        return X_normalized
    
    def split_data(self, X, y_irrigation, y_yield, test_size=0.2, random_state=42):
        """Split train/test"""
        print(f"\n[*] Split des données (test_size={test_size})...")
        
        # Pour la classification d'irrigation
        self.X_train, self.X_test, self.y_train_irrigation, self.y_test_irrigation = \
            train_test_split(X, y_irrigation, test_size=test_size, 
                           random_state=random_state, stratify=y_irrigation)
        
        # Pour la régression de rendement
        _, _, self.y_train_yield, self.y_test_yield = \
            train_test_split(X, y_yield, test_size=test_size, random_state=random_state)
        
        print(f"    Train set: {self.X_train.shape}")
        print(f"    Test set: {self.X_test.shape}")
        print(f"    Irrigation train distribution: {self.y_train_irrigation.value_counts().to_dict()}")
        
        return (self.X_train, self.X_test, 
                self.y_train_irrigation, self.y_test_irrigation,
                self.y_train_yield, self.y_test_yield)
    
    def get_preprocessed_data(self):
        """Retourne toutes les données prétraitées"""
        if self.X_train is None:
            raise ValueError("Exécutez d'abord le pipeline complet")
        
        return {
            'X_train': self.X_train,
            'X_test': self.X_test,
            'y_train_irrigation': self.y_train_irrigation,
            'y_test_irrigation': self.y_test_irrigation,
            'y_train_yield': self.y_train_yield,
            'y_test_yield': self.y_test_yield,
            'feature_names': self.X_train.columns.tolist(),
            'scaler': self.scaler
        }
    
    def run_full_pipeline(self):
        """Exécute le pipeline complet"""
        print(f"\n{'='*60}")
        print("PIPELINE DE PRÉTRAITEMENT")
        print(f"{'='*60}")
        
        # Charger et nettoyer
        self.load_data()
        self.analyze_missing_values()
        self.clean_data()
        
        # Visualiser
        self.visualize_distributions()
        self.visualize_correlations()
        
        # Préparer et normaliser
        X, y_irrigation, y_yield = self.prepare_features_and_targets()
        X_normalized = self.normalize_features(X)
        
        # Split
        self.split_data(X_normalized, y_irrigation, y_yield)
        
        print(f"\n{'='*60}")
        print("PRÉTRAITEMENT TERMINÉ")
        print(f"{'='*60}")
        
        return self.get_preprocessed_data()


if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    preprocessed_data = preprocessor.run_full_pipeline()
    
    print("\n[✓] Les données prétraitées sont prêtes pour le ML")
