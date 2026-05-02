"""
ATELIER 3 - MODÈLE MACHINE LEARNING
====================================

Modèle Random Forest pour:
1. Classification: Prédiction du besoin d'irrigation
2. Régression: Prédiction du rendement agricole

Justification du Random Forest:
- Robustesse aux outliers
- Gère bien les données non-linéaires
- Feature importance intégrée
- Pas sensible à l'échelle des données
- Interprétabilité bonne
"""

import numpy as np
import pandas as pd
import joblib
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                           f1_score, confusion_matrix, classification_report,
                           mean_squared_error, mean_absolute_error, r2_score)
import os

class AgriculturalMLModel:
    """Modèle ML pour prédictions agricoles"""
    
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.clf_irrigation = None
        self.reg_yield = None
        self.feature_names = None
        
    def train_classification_model(self, X_train, y_train):
        """Entraîne le modèle de classification (irrigation)"""
        print("\n[*] Entraînement du modèle de classification (Irrigation)...")
        
        self.clf_irrigation = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=self.random_state,
            n_jobs=-1,
            class_weight='balanced'  # Handle imbalanced classes
        )
        
        self.clf_irrigation.fit(X_train, y_train)
        print("[✓] Modèle de classification entraîné")
        return self.clf_irrigation
    
    def train_regression_model(self, X_train, y_train):
        """Entraîne le modèle de régression (rendement)"""
        print("\n[*] Entraînement du modèle de régression (Rendement)...")
        
        self.reg_yield = RandomForestRegressor(
            n_estimators=100,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=self.random_state,
            n_jobs=-1
        )
        
        self.reg_yield.fit(X_train, y_train)
        print("[✓] Modèle de régression entraîné")
        return self.reg_yield
    
    def evaluate_classification(self, X_test, y_test):
        """Évalue le modèle de classification"""
        print("\n[*] Évaluation du modèle de classification...")
        
        y_pred = self.clf_irrigation.predict(X_test)
        
        # Métriques
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        print(f"\n{'='*60}")
        print("RÉSULTATS - CLASSIFICATION (IRRIGATION)")
        print(f"{'='*60}")
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        print(f"\nMatrice de confusion:")
        print(cm)
        
        # Classification Report
        print(f"\nRapport détaillé:")
        print(classification_report(y_test, y_pred, 
              target_names=['Pas d\'irrigation', 'Irrigation nécessaire']))
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': cm,
            'y_pred': y_pred
        }
    
    def evaluate_regression(self, X_test, y_test):
        """Évalue le modèle de régression"""
        print("\n[*] Évaluation du modèle de régression...")
        
        y_pred = self.reg_yield.predict(X_test)
        
        # Métriques
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n{'='*60}")
        print("RÉSULTATS - RÉGRESSION (RENDEMENT)")
        print(f"{'='*60}")
        print(f"R² Score:         {r2:.4f}")
        print(f"MAE (kg/ha):      {mae:.2f}")
        print(f"RMSE (kg/ha):     {rmse:.2f}")
        print(f"MSE (kg/ha)²:     {mse:.2f}")
        
        # Erreur relative moyenne
        mape = np.mean(np.abs((y_test - y_pred) / y_test)) * 100
        print(f"MAPE (%):         {mape:.2f}%")
        
        return {
            'r2_score': r2,
            'mae': mae,
            'rmse': rmse,
            'mse': mse,
            'mape': mape,
            'y_pred': y_pred
        }
    
    def get_feature_importance(self, top_n=10):
        """Retourne les features les plus importantes"""
        print("\n[*] Analyse de l'importance des features...")
        
        if self.clf_irrigation is None or self.feature_names is None:
            print("[-] Modèles non encore entraînés")
            return None
        
        # Pour la classification
        importances_clf = self.clf_irrigation.feature_importances_
        indices_clf = np.argsort(importances_clf)[::-1][:top_n]
        
        print(f"\n{'='*60}")
        print("IMPORTANCE DES FEATURES - CLASSIFICATION")
        print(f"{'='*60}")
        for i, idx in enumerate(indices_clf):
            print(f"{i+1}. {self.feature_names[idx]}: {importances_clf[idx]:.4f}")
        
        # Pour la régression
        importances_reg = self.reg_yield.feature_importances_
        indices_reg = np.argsort(importances_reg)[::-1][:top_n]
        
        print(f"\n{'='*60}")
        print("IMPORTANCE DES FEATURES - RÉGRESSION")
        print(f"{'='*60}")
        for i, idx in enumerate(indices_reg):
            print(f"{i+1}. {self.feature_names[idx]}: {importances_reg[idx]:.4f}")
        
        return {
            'classification': dict(zip([self.feature_names[i] for i in indices_clf], 
                                      importances_clf[indices_clf])),
            'regression': dict(zip([self.feature_names[i] for i in indices_reg], 
                                  importances_reg[indices_reg]))
        }
    
    def visualize_results(self, results_clf, results_reg, y_test_irr, y_test_yield, 
                         save_path='data/model_results.png'):
        """Visualise les résultats"""
        print("\n[*] Génération des visualisations des résultats...")
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Résultats du Modèle ML - Agriculture', fontsize=16, fontweight='bold')
        
        # 1. Confusion Matrix
        ax = axes[0, 0]
        cm = results_clf['confusion_matrix']
        im = ax.imshow(cm, cmap='Blues', aspect='auto')
        ax.set_title('Matrice de Confusion - Classification', fontweight='bold')
        ax.set_xlabel('Prédiction')
        ax.set_ylabel('Réalité')
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha='center', va='center', color='white', fontweight='bold')
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(['Pas d\'irrig.', 'Irrigation'])
        ax.set_yticklabels(['Pas d\'irrig.', 'Irrigation'])
        
        # 2. Classification Metrics
        ax = axes[0, 1]
        metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
        values = [results_clf['accuracy'], results_clf['precision'], 
                 results_clf['recall'], results_clf['f1_score']]
        bars = ax.bar(metrics, values, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
        ax.set_title('Métriques de Classification', fontweight='bold')
        ax.set_ylim([0, 1])
        ax.grid(True, alpha=0.3, axis='y')
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, 
                   f'{val:.3f}', ha='center', va='bottom', fontweight='bold')
        
        # 3. Prédictions vs Réalité (Rendement)
        ax = axes[1, 0]
        y_pred_yield = results_reg['y_pred']
        ax.scatter(y_test_yield, y_pred_yield, alpha=0.6, edgecolors='k')
        min_val = min(y_test_yield.min(), y_pred_yield.min())
        max_val = max(y_test_yield.max(), y_pred_yield.max())
        ax.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='Parfait')
        ax.set_xlabel('Rendement Réel (kg/ha)')
        ax.set_ylabel('Rendement Prédit (kg/ha)')
        ax.set_title('Régression - Prédictions vs Réalité', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 4. Régression Metrics
        ax = axes[1, 1]
        metrics_reg = ['R² Score', 'MAE\n(kg/ha)', 'RMSE\n(kg/ha)']
        values_reg = [results_reg['r2_score'], results_reg['mae']/1000, 
                     results_reg['rmse']/1000]  # Divisé par 1000 pour affichage
        bars = ax.bar(metrics_reg, values_reg, color=['#9467bd', '#8c564b', '#e377c2'])
        ax.set_title('Métriques de Régression', fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        for bar, val in zip(bars, values_reg):
            label = f'{val:.3f}' if val < 1 else f'{val:.1f}'
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, 
                   label, ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[✓] Visualisations sauvegardées: {save_path}")
        plt.close()
    
    def save_models(self, clf_path='models/model_irrigation.joblib', 
                   reg_path='models/model_yield.joblib'):
        """Sauvegarde les modèles"""
        os.makedirs(os.path.dirname(clf_path), exist_ok=True)
        
        joblib.dump(self.clf_irrigation, clf_path)
        joblib.dump(self.reg_yield, reg_path)
        
        print(f"\n[✓] Modèles sauvegardés:")
        print(f"    - Classification: {clf_path}")
        print(f"    - Régression: {reg_path}")
    
    def load_models(self, clf_path='models/model_irrigation.joblib',
                   reg_path='models/model_yield.joblib'):
        """Charge les modèles sauvegardés"""
        self.clf_irrigation = joblib.load(clf_path)
        self.reg_yield = joblib.load(reg_path)
        print(f"[✓] Modèles chargés depuis {clf_path} et {reg_path}")
    
    def predict(self, X_sample):
        """Fait une prédiction sur un nouvel échantillon"""
        if self.clf_irrigation is None or self.reg_yield is None:
            raise ValueError("Modèles non entraînés ou non chargés")
        
        irrigation_pred = self.clf_irrigation.predict(X_sample)[0]
        irrigation_proba = self.clf_irrigation.predict_proba(X_sample)[0]
        yield_pred = self.reg_yield.predict(X_sample)[0]
        
        return {
            'irrigation_needed': bool(irrigation_pred),
            'irrigation_probability': float(irrigation_proba[1]),
            'predicted_yield_kg_per_ha': float(yield_pred)
        }


if __name__ == "__main__":
    print("Ce module doit être utilisé avec data_preprocessor.py")
    print("Voir main.py pour un exemple d'utilisation complet")
