import requests

API_URL = 'http://localhost:5000'

# Le cas qui DOIT déclencher une irrigation
irrigation_case = {
    'temperature_C': 33.1,
    'humidity_percent': 40.0,
    'light_intensity_umol': 683.0,
    'soil_ph': 6.75,
    'days_since_planting': 128,
    'precipitation_mm': 1.55
}

print("🧪 TEST AVEC LES PARAMÈTRES QUI NÉCESSITENT IRRIGATION:\n")
print(f"Température: {irrigation_case['temperature_C']}°C")
print(f"Humidité: {irrigation_case['humidity_percent']}%")
print(f"Lumière: {irrigation_case['light_intensity_umol']} µmol/m²/s")
print(f"pH sol: {irrigation_case['soil_ph']}")
print(f"Jours: {irrigation_case['days_since_planting']}")
print(f"Précipitation: {irrigation_case['precipitation_mm']}mm")

try:
    response = requests.post(f'{API_URL}/predict', json=irrigation_case, timeout=5)
    result = response.json()
    
    print(f"\n✅ RÉSULTAT:")
    print(f"Irrigation: {result.get('irrigation_needed')}")
    print(f"Probabilité d'irrigation: {result.get('irrigation_probability'):.1%}")
    print(f"Rendement: {result.get('predicted_yield_kg_per_ha'):.0f} kg/ha")
    print(f"Confiance: {result.get('confidence_score'):.1%}")
    print(f"Recommandation: {result.get('recommendation')}")
except Exception as e:
    print(f'❌ Erreur: {e}')
