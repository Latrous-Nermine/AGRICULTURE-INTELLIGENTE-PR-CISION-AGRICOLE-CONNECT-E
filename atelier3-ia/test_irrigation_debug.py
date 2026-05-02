import requests
import json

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

try:
    response = requests.post(f'{API_URL}/predict', json=irrigation_case, timeout=5)
    result = response.json()
    
    print("📋 RÉPONSE COMPLÈTE:")
    print(json.dumps(result, indent=2, default=str))
except Exception as e:
    print(f'❌ Erreur: {e}')
