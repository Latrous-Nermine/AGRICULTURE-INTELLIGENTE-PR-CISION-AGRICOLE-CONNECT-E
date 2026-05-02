#!/usr/bin/env python3
"""
Script pour générer un CSV de capteurs agricoles pour InfluxDB
"""

import csv
import random
from datetime import datetime, timedelta

def generate_sensor_data(filename="sensors_data.csv", days=7):
    """
    Génère un CSV avec des données réalistes de capteurs agricoles
    """
    
    # Paramètres réalistes
    base_temp = 20
    base_humidity = 65
    base_ph = 7.0
    base_light = 50000
    base_rain = 0
    
    rows = []
    now = datetime.now()
    
    # Générer des données pour les N derniers jours
    for day in range(days, 0, -1):
        # Générer 24 mesures par jour (hourly)
        for hour in range(24):
            timestamp = now - timedelta(days=day, hours=hour)
            
            # Variations réalistes
            temp = base_temp + random.uniform(-5, 10) + 3 * (hour - 12) / 12  # Plus chaud le jour
            humidity = base_humidity + random.uniform(-10, 10)
            ph = base_ph + random.uniform(-0.3, 0.3)
            light = base_light + random.uniform(-20000, 30000)
            light = max(0, light)  # Pas négatif
            rainfall = random.choice([0, 0, 0, 0, 0.5, 1.0, 2.0])  # Pluie occasionnelle
            
            rows.append({
                'timestamp': timestamp.isoformat(),
                'temperature_C': round(temp, 2),
                'humidity_percent': round(max(0, min(100, humidity)), 2),
                'soil_pH': round(ph, 2),
                'light_intensity_lux': round(light, 0),
                'rainfall_mm': round(rainfall, 2),
                'days_count': day
            })
    
    # Écrire le CSV
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'timestamp', 'temperature_C', 'humidity_percent', 
            'soil_pH', 'light_intensity_lux', 'rainfall_mm', 'days_count'
        ])
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"✅ CSV généré: {filename}")
    print(f"   📊 Lignes: {len(rows)}")
    print(f"   📅 Période: {days} jours")
    print(f"   🔢 Mesures par jour: 24 (horaires)")
    
    # Aperçu
    print(f"\n   Premiers enregistrements:")
    for row in rows[:3]:
        print(f"   {row}")
    
    return filename

if __name__ == "__main__":
    print("\n" + "="*70)
    print("  📊 GÉNÉRATEUR CSV POUR INFLUXDB")
    print("="*70 + "\n")
    
    generate_sensor_data("sensors_data.csv", days=7)
    
    print("\n📝 Format:")
    print("   - timestamp: ISO format (pour InfluxDB)")
    print("   - temperature_C: 15-35°C")
    print("   - humidity_percent: 40-90%")
    print("   - soil_pH: 6.5-7.5")
    print("   - light_intensity_lux: 0-100000 lux")
    print("   - rainfall_mm: 0-2mm")
    print("   - days_count: 1-7 jours")
    
    print("\n💡 Comment importer dans InfluxDB:")
    print("   1. Accédez à http://localhost:8086")
    print("   2. Créez une bucket 'agriculture'")
    print("   3. Allez à Data → Upload CSV")
    print("   4. Sélectionnez sensors_data.csv")
    print("   5. Créez un dashboard Grafana dessus!")
