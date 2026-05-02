import pandas as pd

df = pd.read_csv('data/dataset_agricole.csv')
irrigation_cases = df[df['irrigation_needed'] == 1]

print(f"Total cas avec irrigation: {len(irrigation_cases)}")
print(f"\n✅ Les CONDITIONS EXACTES DU TEST:")
print(f"Température: 33.1°C")
print(f"Humidité: 40.0%")
print(f"Précipitation: 1.55mm")

print(f"\n📊 Distribution des cas positifs:")
print(f"Humidité basse (<50%): {len(irrigation_cases[irrigation_cases['humidity_percent'] < 50])}")
print(f"Temp >30°C: {len(irrigation_cases[irrigation_cases['temperature_C'] > 30])}")
print(f"Pluie <5mm: {len(irrigation_cases[irrigation_cases['precipitation_mm'] < 5])}")

# Cas avec conditions similaires
similar = irrigation_cases[(irrigation_cases['temperature_C'] > 30) & (irrigation_cases['humidity_percent'] < 45)]
print(f"\n📍 Cas avec temp>30 ET humidité<45%: {len(similar)}")
if len(similar) > 0:
    print(similar[['temperature_C', 'humidity_percent', 'precipitation_mm', 'irrigation_needed']].head())
