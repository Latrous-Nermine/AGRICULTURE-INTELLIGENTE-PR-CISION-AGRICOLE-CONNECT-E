import pandas as pd

# Charger le dataset
df = pd.read_csv('data/dataset_agricole.csv')

# Chercher les cas avec irrigation_needed = 1
irrigation_cases = df[df['irrigation_needed'] == 1]

print(f'Total cas avec irrigation: {len(irrigation_cases)} / {len(df)} ({len(irrigation_cases)/len(df)*100:.1f}%)')
if len(irrigation_cases) > 0:
    print(f'\n📋 Premiers 3 cas avec irrigation_needed = 1:')
    print(irrigation_cases.head(3)[['temperature_C', 'humidity_percent', 'light_intensity_umol', 'soil_ph', 'days_since_planting', 'precipitation_mm', 'irrigation_needed']].to_string())
    
    print(f'\n📊 Statistiques des cas avec irrigation:')
    stats_df = irrigation_cases[['temperature_C', 'humidity_percent', 'precipitation_mm']]
    print(f"Temp moyenne: {stats_df['temperature_C'].mean():.1f}°C (range: {stats_df['temperature_C'].min():.1f}-{stats_df['temperature_C'].max():.1f})")
    print(f"Humidité moyenne: {stats_df['humidity_percent'].mean():.1f}% (range: {stats_df['humidity_percent'].min():.1f}-{stats_df['humidity_percent'].max():.1f})")
    print(f"Précipitation moyenne: {stats_df['precipitation_mm'].mean():.2f}mm (range: {stats_df['precipitation_mm'].min():.2f}-{stats_df['precipitation_mm'].max():.2f})")
    
    # Test avec le premier cas réel
    first_case = irrigation_cases.iloc[0]
    print(f"\n🧪 Cas réel qui nécessite irrigation:")
    test_data = {
        'temperature_C': float(first_case['temperature_C']),
        'humidity_percent': float(first_case['humidity_percent']),
        'light_intensity_umol': float(first_case['light_intensity_umol']),
        'soil_ph': float(first_case['soil_ph']),
        'days_since_planting': int(first_case['days_since_planting']),
        'precipitation_mm': float(first_case['precipitation_mm'])
    }
    
    print(f"\n✅ Température: {test_data['temperature_C']:.1f}°C")
    print(f"✅ Humidité: {test_data['humidity_percent']:.1f}%")
    print(f"✅ Lumière: {test_data['light_intensity_umol']:.1f} µmol/m²/s")
    print(f"✅ pH sol: {test_data['soil_ph']:.2f}")
    print(f"✅ Jours depuis plantation: {test_data['days_since_planting']}")
    print(f"✅ Précipitation: {test_data['precipitation_mm']:.2f}mm")
else:
    print('⚠️ Aucun cas avec irrigation_needed = 1 trouvé dans le dataset!')
    print('\nℹ️ Cela signifie que le dataset généré aléatoirement n\'a pas contenus de cas positifs.')
