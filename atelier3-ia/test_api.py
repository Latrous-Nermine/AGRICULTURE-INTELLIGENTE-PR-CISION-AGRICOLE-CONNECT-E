#!/usr/bin/env python
"""
Script de test pour l'API de prédiction agricole
Teste plusieurs scénarios et affiche les résultats
"""

import requests
import json
from datetime import datetime

API_URL = "http://localhost:5000"

# Définir les scénarios de test
scenarios = {
    "Sec et Chaud (irrigation nécessaire)": {
        "temperature_C": 38,
        "humidity_percent": 20,
        "light_intensity_umol": 900,
        "soil_ph": 6.8,
        "days_since_planting": 45,
        "precipitation_mm": 0
    },
    "Optimal (pas d'irrigation)": {
        "temperature_C": 22,
        "humidity_percent": 72,
        "light_intensity_umol": 650,
        "soil_ph": 6.8,
        "days_since_planting": 60,
        "precipitation_mm": 4
    },
    "Très Humide (trop d'eau)": {
        "temperature_C": 18,
        "humidity_percent": 95,
        "light_intensity_umol": 200,
        "soil_ph": 6.5,
        "days_since_planting": 30,
        "precipitation_mm": 20
    },
    "Froid et Sec": {
        "temperature_C": 8,
        "humidity_percent": 35,
        "light_intensity_umol": 150,
        "soil_ph": 7.2,
        "days_since_planting": 20,
        "precipitation_mm": 1
    },
    "Très Chaud": {
        "temperature_C": 42,
        "humidity_percent": 15,
        "light_intensity_umol": 1000,
        "soil_ph": 6.5,
        "days_since_planting": 50,
        "precipitation_mm": 0
    },
    "Plante Jeune": {
        "temperature_C": 20,
        "humidity_percent": 80,
        "light_intensity_umol": 400,
        "soil_ph": 6.8,
        "days_since_planting": 5,
        "precipitation_mm": 5
    }
}

def test_predict(scenario_name, data):
    """Teste une prédiction"""
    try:
        response = requests.post(f"{API_URL}/predict", json=data, timeout=5)
        response.raise_for_status()
        result = response.json()
        
        print(f"\n{'='*70}")
        print(f"📋 SCÉNARIO: {scenario_name}")
        print(f"{'='*70}")
        print(f"\n🌡️  ENTRÉES:")
        print(f"   Température: {data['temperature_C']}°C")
        print(f"   Humidité: {data['humidity_percent']}%")
        print(f"   Lumière: {data['light_intensity_umol']} µmol/m²/s")
        print(f"   pH Sol: {data['soil_ph']}")
        print(f"   Jours depuis plantation: {data['days_since_planting']}")
        print(f"   Précipitations: {data['precipitation_mm']} mm")
        
        print(f"\n📊 RÉSULTATS:")
        pred = result['prediction']
        print(f"   Irrigation: {'✓ OUI' if pred['irrigation_needed'] else '✗ NON'}")
        print(f"   Probabilité: {pred['irrigation_probability']*100:.2f}%")
        print(f"   Rendement: {pred['predicted_yield_kg_per_ha']:.0f} kg/ha")
        print(f"   Confiance: {pred['confidence_score']*100:.2f}%")
        
        print(f"\n💡 RECOMMANDATION:")
        print(f"   {result['recommendation']}")
        
        # Afficher l'historique après chaque prédiction
        print(f"\n📈 HISTORIQUE CUMULÉ:")
        history_response = requests.get(f"{API_URL}/api/predictions-history", timeout=5)
        if history_response.ok:
            history = history_response.json()
            print(f"   Total prédictions: {history['count']}")
            if history['count'] > 0:
                stats = history['stats']
                print(f"   Temp moyenne: {stats['avg_temperature']:.2f}°C")
                print(f"   Humidité moyenne: {stats['avg_humidity']:.2f}%")
                print(f"   Rendement moyen: {stats['avg_yield']:.0f} kg/ha")
                print(f"   Cas d'irrigation: {stats['irrigation_count']}")
                
                print(f"\n   🔍 Toutes les prédictions:")
                for i, pred_hist in enumerate(history['predictions'], 1):
                    print(f"      {i}. Temp={pred_hist['temperature_C']}°C, "
                          f"Hum={pred_hist['humidity_percent']}%, "
                          f"Irrig={'✓' if pred_hist['irrigation_needed'] else '✗'}, "
                          f"Yield={pred_hist['predicted_yield_kg_per_ha']:.0f}kg/ha, "
                          f"Conf={pred_hist['confidence_score']*100:.1f}%")
        
        return pred
        
    except Exception as e:
        print(f"\n❌ ERREUR: {scenario_name}")
        print(f"   {str(e)}")
        return None

def test_health():
    """Teste le endpoint /health"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        response.raise_for_status()
        result = response.json()
        
        print(f"\n{'='*70}")
        print(f"🏥 STATUT DE SANTÉ")
        print(f"{'='*70}")
        print(f"   Status: {result['status']}")
        print(f"   Modèles chargés: {'✓ OUI' if result['models_loaded'] else '✗ NON'}")
        print(f"   Timestamp: {result['timestamp']}")
        
    except Exception as e:
        print(f"❌ ERREUR /health: {str(e)}")

def test_features():
    """Teste le endpoint /features"""
    try:
        response = requests.get(f"{API_URL}/features", timeout=5)
        response.raise_for_status()
        result = response.json()
        
        print(f"\n{'='*70}")
        print(f"📋 FEATURES DISPONIBLES")
        print(f"{'='*70}")
        for feature_name, feature_info in result['features'].items():
            print(f"\n   {feature_name}:")
            print(f"      Description: {feature_info['description']}")
            print(f"      Min: {feature_info['min']}, Max: {feature_info['max']}")
            if 'optimal_range' in feature_info:
                print(f"      Optimal: {feature_info['optimal_range']}")
            print(f"      Unité: {feature_info['unit']}")
        
    except Exception as e:
        print(f"❌ ERREUR /features: {str(e)}")

def test_predictions_history():
    """Teste le endpoint /api/predictions-history"""
    try:
        response = requests.get(f"{API_URL}/api/predictions-history", timeout=5)
        response.raise_for_status()
        result = response.json()
        
        print(f"\n{'='*70}")
        print(f"📈 HISTORIQUE DES PRÉDICTIONS")
        print(f"{'='*70}")
        print(f"   Total prédictions: {result['count']}")
        
        if result['count'] > 0:
            stats = result['stats']
            print(f"\n   Statistiques:")
            print(f"      Temp moyenne: {stats['avg_temperature']:.2f}°C")
            print(f"      Humidité moyenne: {stats['avg_humidity']:.2f}%")
            print(f"      Rendement moyen: {stats['avg_yield']:.0f} kg/ha")
            print(f"      Cas d'irrigation: {stats['irrigation_count']}")
            
            print(f"\n   Dernières 3 prédictions:")
            for i, pred in enumerate(result['predictions'][-3:], 1):
                print(f"      {i}. Temp={pred['temperature_C']}°C, Hum={pred['humidity_percent']}%, "
                      f"Irrig={'Oui' if pred['irrigation_needed'] else 'Non'}, "
                      f"Rendement={pred['predicted_yield_kg_per_ha']:.0f}kg/ha")
        else:
            print("   Aucune prédiction effectuée yet")
        
    except Exception as e:
        print(f"❌ ERREUR /api/predictions-history: {str(e)}")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 TESTS DE L'API AGRICULTURE INTELLIGENTE")
    print("="*70)
    
    # Test de santé
    test_health()
    
    # Test des features
    test_features()
    
    # Tests des scénarios
    print(f"\n\n{'='*70}")
    print(f"🧪 EXÉCUTION DES SCÉNARIOS DE PRÉDICTION")
    print(f"{'='*70}")
    
    predictions_results = {}
    for scenario_name, data in scenarios.items():
        result = test_predict(scenario_name, data)
        if result:
            predictions_results[scenario_name] = result
    
    # Historique final
    test_predictions_history()
    
    # Comparatif final
    print(f"\n\n{'='*70}")
    print(f"📊 COMPARATIF FINAL DES PRÉDICTIONS")
    print(f"{'='*70}")
    
    print(f"\n{'Scénario':<35} {'Irrigation':<15} {'Rendement':<15} {'Confiance':<10}")
    print(f"{'-'*75}")
    
    for scenario_name, pred in predictions_results.items():
        irrigation = '✓ OUI' if pred['irrigation_needed'] else '✗ NON'
        rendement = f"{pred['predicted_yield_kg_per_ha']:.0f} kg/ha"
        confiance = f"{pred['confidence_score']*100:.1f}%"
        print(f"{scenario_name:<35} {irrigation:<15} {rendement:<15} {confiance:<10}")
    
    print(f"\n{'='*70}")
    print(f"✓ Tests terminés!")
    print(f"{'='*70}\n")
