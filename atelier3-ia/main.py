"""
ATELIER 3 - SCRIPT PRINCIPAL D'ENTRAÎNEMENT
=============================================

Orchestration complète:
1. Génération du dataset
2. Prétraitement
3. Entraînement du modèle
4. Évaluation
5. Sauvegarde
"""

import sys
import os

# Ajouter le répertoire courant au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dataset_generator import AgriculturalDatasetGenerator
from data_preprocessor import DataPreprocessor
from ml_model import AgriculturalMLModel


def main():
    print("\n" + "="*70)
    print("ATELIER 3 - PIPELINE COMPLET D'IA POUR L'AGRICULTURE")
    print("="*70)
    
    # ========== ÉTAPE 1: GÉNÉRATION DU DATASET ==========
    print("\n[ÉTAPE 1] Génération du Dataset")
    print("-" * 70)
    generator = AgriculturalDatasetGenerator(n_samples=1000, seed=42)
    df = generator.generate()
    generator.save('data/dataset_agricole.csv')
    
    stats = generator.get_statistics()
    print(f"\nStatistiques clés:")
    print(f"  - Ratio irrigation nécessaire: {stats['irrigation_ratio']:.2%}")
    print(f"  - Rendement moyen: {stats['yield_mean']:.0f} kg/ha")
    print(f"  - Rendement std: {stats['yield_std']:.0f} kg/ha")
    
    # ========== ÉTAPE 2: PRÉTRAITEMENT ==========
    print("\n[ÉTAPE 2] Prétraitement des Données")
    print("-" * 70)
    preprocessor = DataPreprocessor('data/dataset_agricole.csv')
    preprocessed_data = preprocessor.run_full_pipeline()
    
    # ========== ÉTAPE 3: ENTRAÎNEMENT ==========
    print("\n[ÉTAPE 3] Entraînement des Modèles ML")
    print("-" * 70)
    
    model = AgriculturalMLModel()
    model.feature_names = preprocessed_data['feature_names']
    
    # Entraîner les modèles
    model.train_classification_model(
        preprocessed_data['X_train'],
        preprocessed_data['y_train_irrigation']
    )
    
    model.train_regression_model(
        preprocessed_data['X_train'],
        preprocessed_data['y_train_yield']
    )
    
    # ========== ÉTAPE 4: ÉVALUATION ==========
    print("\n[ÉTAPE 4] Évaluation des Modèles")
    print("-" * 70)
    
    results_clf = model.evaluate_classification(
        preprocessed_data['X_test'],
        preprocessed_data['y_test_irrigation']
    )
    
    results_reg = model.evaluate_regression(
        preprocessed_data['X_test'],
        preprocessed_data['y_test_yield']
    )
    
    # ========== ÉTAPE 5: ANALYSE DES FEATURES ==========
    print("\n[ÉTAPE 5] Importance des Features")
    print("-" * 70)
    
    feature_importance = model.get_feature_importance(top_n=6)
    
    # ========== ÉTAPE 6: VISUALISATIONS ==========
    print("\n[ÉTAPE 6] Génération des Visualisations")
    print("-" * 70)
    
    model.visualize_results(
        results_clf,
        results_reg,
        preprocessed_data['y_test_irrigation'],
        preprocessed_data['y_test_yield']
    )
    
    # ========== ÉTAPE 7: SAUVEGARDE ==========
    print("\n[ÉTAPE 7] Sauvegarde des Modèles")
    print("-" * 70)
    
    model.save_models(
        'models/model_irrigation.joblib',
        'models/model_yield.joblib'
    )
    
    # Sauvegarder aussi le scaler (IMPORTANT!)
    import joblib
    joblib.dump(preprocessed_data['scaler'], 'models/scaler.joblib')
    print("[✓] Scaler sauvegardé: models/scaler.joblib")
    
    # ========== ÉTAPE 8: TEST DE PRÉDICTION ==========
    print("\n[ÉTAPE 8] Test de Prédiction")
    print("-" * 70)
    
    # Prendre un échantillon du test set
    test_sample = preprocessed_data['X_test'].iloc[:1]
    prediction = model.predict(test_sample)
    
    print(f"\nPrédiction sur un échantillon:")
    print(f"  - Irrigation nécessaire: {prediction['irrigation_needed']}")
    print(f"  - Probabilité d'irrigation: {prediction['irrigation_probability']:.2%}")
    print(f"  - Rendement prédit: {prediction['predicted_yield_kg_per_ha']:.0f} kg/ha")
    
    # ========== RÉSUMÉ FINAL ==========
    print("\n" + "="*70)
    print("RÉSUMÉ FINAL")
    print("="*70)
    print(f"\n✓ Pipeline complété avec succès!")
    print(f"\nFichiers générés:")
    print(f"  - Dataset: data/dataset_agricole.csv")
    print(f"  - Visualisations: data/distributions.png")
    print(f"  - Corrélations: data/correlation_matrix.png")
    print(f"  - Résultats: data/model_results.png")
    print(f"  - Modèles: models/model_irrigation.joblib")
    print(f"             models/model_yield.joblib")
    print(f"             models/scaler.joblib")
    
    print(f"\nPerformances principales:")
    print(f"  Classification - Accuracy: {results_clf['accuracy']:.4f}")
    print(f"  Classification - F1-Score: {results_clf['f1_score']:.4f}")
    print(f"  Régression - R² Score: {results_reg['r2_score']:.4f}")
    print(f"  Régression - RMSE: {results_reg['rmse']:.2f} kg/ha")
    
    print(f"\nProchaine étape: Lancer l'API Flask via 'python api_server.py'")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
