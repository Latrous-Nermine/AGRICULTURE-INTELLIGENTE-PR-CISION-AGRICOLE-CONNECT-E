"""
EXEMPLE D'INTÉGRATION COMPLÈTE
================================

Ce script montre comment intégrer:
1. Données MQTT
2. API ML
3. ThingsBoard
4. Alarmes

Scénario: Un capteur MQTT envoie des données → 
          API ML prédit → ThingsBoard stocke → Alarme si nécessaire
"""

import paho.mqtt.client as mqtt
import requests
import json
import time
import threading
from datetime import datetime


class AgriculturalIntegration:
    """Intègre tous les composants"""
    
    def __init__(self):
        self.mqtt_client = None
        self.api_url = 'http://localhost:5000'
        self.mqtt_broker = 'localhost'
        self.mqtt_port = 1883
        self.running = True
        
        # Configuration des seuils d'alerte
        self.alert_thresholds = {
            'irrigation_probability': 0.75,
            'yield_critical_low': 2000,
            'temperature_high': 30,
            'humidity_low': 40
        }
    
    def setup_mqtt(self):
        """Configure MQTT"""
        print("[*] Configuration MQTT...")
        
        self.mqtt_client = mqtt.Client(client_id="IntegrationClient")
        self.mqtt_client.on_connect = self._on_mqtt_connect
        self.mqtt_client.on_message = self._on_mqtt_message
        
        try:
            self.mqtt_client.connect(self.mqtt_broker, self.mqtt_port, keepalive=60)
            self.mqtt_client.loop_start()
            print("[✓] MQTT connecté")
            return True
        except Exception as e:
            print(f"[-] Erreur MQTT: {e}")
            return False
    
    def _on_mqtt_connect(self, client, userdata, flags, rc):
        """Callback MQTT connect"""
        if rc == 0:
            print("[✓] Connecté au broker MQTT")
            # S'abonner aux données des capteurs
            self.mqtt_client.subscribe("agriculture/sensors/all", qos=1)
    
    def _on_mqtt_message(self, client, userdata, msg):
        """Callback MQTT message"""
        try:
            payload = json.loads(msg.payload.decode())
            print(f"\n[MQTT] Données reçues: {payload['timestamp']}")
            
            # Traiter les données
            self._process_sensor_data(payload)
        except Exception as e:
            print(f"[-] Erreur: {e}")
    
    def _process_sensor_data(self, sensor_data):
        """Traite les données des capteurs"""
        
        print("  1. Préparation des données...")
        
        # Préparer pour l'API ML
        prediction_data = {
            'temperature_C': sensor_data.get('temperature_C', 22),
            'humidity_percent': sensor_data.get('humidity_percent', 65),
            'light_intensity_umol': sensor_data.get('light_intensity_umol', 500),
            'soil_ph': sensor_data.get('soil_ph', 6.8),
            'days_since_planting': sensor_data.get('days_since_planting', 45),
            'precipitation_mm': sensor_data.get('precipitation_mm', 0)
        }
        
        # Appeler l'API ML
        print("  2. Appel API ML...")
        prediction = self._call_ml_api(prediction_data)
        
        if prediction:
            # Combiner données et prédictions
            enriched_data = {
                **sensor_data,
                **prediction.get('prediction', {}),
                'recommendation': prediction.get('recommendation', 'N/A'),
                'confidence': prediction.get('prediction', {}).get('confidence_score', 0)
            }
            
            # Vérifier les alarmes
            print("  3. Vérification des alarmes...")
            alarms = self._check_alarms(enriched_data)
            
            # Envoyer à ThingsBoard
            print("  4. Envoi à ThingsBoard...")
            self._send_to_thingsboard(enriched_data, alarms)
            
            # Afficher le résumé
            self._display_summary(enriched_data, alarms)
    
    def _call_ml_api(self, data):
        """Appelle l'API ML"""
        try:
            response = requests.post(
                f'{self.api_url}/predict',
                json=data,
                timeout=5
            )
            
            if response.status_code == 200:
                print("     ✓ Prédiction obtenue")
                return response.json()
            else:
                print(f"     [-] Erreur API: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"     [-] Erreur: {e}")
            return None
    
    def _check_alarms(self, data):
        """Vérifie les conditions d'alerte"""
        alarms = []
        
        # Alerte irrigation urgente
        if data.get('irrigation_probability', 0) > self.alert_thresholds['irrigation_probability']:
            alarms.append({
                'type': 'IRRIGATION_URGENT',
                'severity': 'HIGH',
                'value': data['irrigation_probability'],
                'message': f'⚠️ Irrigation URGENTE (Probabilité: {data["irrigation_probability"]:.1%})'
            })
        
        # Alerte rendement critique
        if data.get('predicted_yield_kg_per_ha', 0) < self.alert_thresholds['yield_critical_low']:
            alarms.append({
                'type': 'YIELD_CRITICAL',
                'severity': 'HIGH',
                'value': data['predicted_yield_kg_per_ha'],
                'message': f'⚠️ Rendement critique ({data["predicted_yield_kg_per_ha"]:.0f} kg/ha)'
            })
        
        # Alerte température haute
        if data.get('temperature_C', 0) > self.alert_thresholds['temperature_high']:
            alarms.append({
                'type': 'TEMPERATURE_HIGH',
                'severity': 'MEDIUM',
                'value': data['temperature_C'],
                'message': f'🌡️ Température élevée: {data["temperature_C"]:.1f}°C'
            })
        
        # Alerte humidité basse
        if data.get('humidity_percent', 0) < self.alert_thresholds['humidity_low']:
            alarms.append({
                'type': 'HUMIDITY_LOW',
                'severity': 'MEDIUM',
                'value': data['humidity_percent'],
                'message': f'💧 Humidité critique: {data["humidity_percent"]:.1f}%'
            })
        
        if alarms:
            print(f"     ⚠️ {len(alarms)} alarme(s) détectée(s)")
        else:
            print("     ✓ Pas d'alerte")
        
        return alarms
    
    def _send_to_thingsboard(self, data, alarms):
        """Envoie les données et alarmes à ThingsBoard"""
        # Cette fonction nécessiterait une configuration ThingsBoard
        # Pour le moment, on simule l'envoi
        
        telemetry_data = {
            'temperature_C': data.get('temperature_C'),
            'humidity_percent': data.get('humidity_percent'),
            'soil_ph': data.get('soil_ph'),
            'irrigation_needed': data.get('irrigation_needed'),
            'irrigation_probability': data.get('irrigation_probability'),
            'predicted_yield_kg_per_ha': data.get('predicted_yield_kg_per_ha'),
            'alarm_count': len(alarms),
            'timestamp': int(time.time() * 1000)
        }
        
        # Simuler l'envoi
        print(f"     → Télémétrie envoyée: {len(telemetry_data)} champs")
        
        if alarms:
            print(f"     → Alarmes envoyées: {len(alarms)}")
    
    def _display_summary(self, data, alarms):
        """Affiche un résumé"""
        
        print("\n" + "="*70)
        print("RÉSUMÉ DE L'ANALYSE")
        print("="*70)
        
        print("\n📊 CONDITIONS ACTUELLES:")
        print(f"  Température: {data['temperature_C']:.1f}°C")
        print(f"  Humidité: {data['humidity_percent']:.1f}%")
        print(f"  pH sol: {data['soil_ph']:.2f}")
        print(f"  Luminosité: {data['light_intensity_umol']:.0f} µmol/m²/s")
        
        print("\n🤖 PRÉDICTIONS ML:")
        print(f"  Irrigation nécessaire: {data['irrigation_needed']}")
        print(f"  Probabilité irrigation: {data['irrigation_probability']:.1%}")
        print(f"  Rendement prédit: {data['predicted_yield_kg_per_ha']:.0f} kg/ha")
        print(f"  Confiance: {data['confidence']:.1%}")
        
        print(f"\n💡 RECOMMANDATION:")
        print(f"  {data['recommendation']}")
        
        if alarms:
            print(f"\n⚠️ ALERTES ({len(alarms)}):")
            for alarm in alarms:
                print(f"  [{alarm['severity']}] {alarm['message']}")
        else:
            print(f"\n✓ AUCUNE ALERTE")
        
        print("\n" + "="*70 + "\n")
    
    def run_continuous_monitoring(self, duration=None):
        """Lance le monitoring continu"""
        print("\n" + "="*70)
        print("MONITORING CONTINU - AGRICULTURE INTELLIGENTE")
        print("="*70)
        
        if not self.setup_mqtt():
            print("[-] Impossible de se connecter")
            return
        
        print("\n[*] En attente de données MQTT...")
        print("[*] Appuyez sur Ctrl+C pour arrêter\n")
        
        try:
            if duration:
                time.sleep(duration)
            else:
                while self.running:
                    time.sleep(1)
        except KeyboardInterrupt:
            print("\n[*] Arrêt du monitoring...")
        finally:
            self.stop()
    
    def run_demo(self):
        """Exécute une démonstration avec données simulées"""
        print("\n" + "="*70)
        print("DÉMONSTRATION - INTÉGRATION COMPLÈTE")
        print("="*70)
        
        print("\n[*] Simulation de données MQTT...")
        
        # Scénario 1: Conditions optimales
        print("\n--- Scénario 1: Conditions Optimales ---")
        self._process_sensor_data({
            'timestamp': datetime.now().isoformat(),
            'temperature_C': 22.5,
            'humidity_percent': 70.0,
            'light_intensity_umol': 550,
            'soil_ph': 6.8,
            'days_since_planting': 45,
            'precipitation_mm': 5.0
        })
        time.sleep(2)
        
        # Scénario 2: Stress d'irrigation
        print("\n--- Scénario 2: Stress d'Irrigation ---")
        self._process_sensor_data({
            'timestamp': datetime.now().isoformat(),
            'temperature_C': 28.5,
            'humidity_percent': 35.0,
            'light_intensity_umol': 750,
            'soil_ph': 6.9,
            'days_since_planting': 60,
            'precipitation_mm': 0.5
        })
        time.sleep(2)
        
        # Scénario 3: Anomalie
        print("\n--- Scénario 3: Anomalie Détectée ---")
        self._process_sensor_data({
            'timestamp': datetime.now().isoformat(),
            'temperature_C': 35.2,
            'humidity_percent': 25.0,
            'light_intensity_umol': 900,
            'soil_ph': 8.5,
            'days_since_planting': 75,
            'precipitation_mm': 0.0
        })
        
        print("\n[✓] Démonstration terminée")
    
    def stop(self):
        """Arrête le monitoring"""
        self.running = False
        if self.mqtt_client:
            self.mqtt_client.loop_stop()
            self.mqtt_client.disconnect()
        print("[✓] Monitoring arrêté")


def main():
    """Script principal"""
    import sys
    
    print("\n" + "="*70)
    print("INTÉGRATION COMPLÈTE - AGRICULTURE INTELLIGENTE")
    print("="*70)
    
    integration = AgriculturalIntegration()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        # Mode démonstration
        integration.run_demo()
    else:
        # Mode monitoring continu
        integration.run_continuous_monitoring()


if __name__ == "__main__":
    main()
