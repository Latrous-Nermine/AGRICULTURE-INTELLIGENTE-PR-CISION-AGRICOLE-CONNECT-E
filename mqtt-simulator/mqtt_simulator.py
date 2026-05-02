"""
MQTT SIMULATOR - CAPTEURS AGRICOLES SIMULÉS
=============================================

Simule des capteurs IoT envoyant des données via MQTT:
- Température
- Humidité
- Luminosité
- pH du sol
- Précipitations

Les données sont envoyées à un broker MQTT
"""

import paho.mqtt.client as mqtt
import json
import time
import numpy as np
from datetime import datetime
import threading
import signal
import sys


class SensorSimulator:
    """Simule des capteurs agricoles"""
    
    def __init__(self, broker_address='localhost', broker_port=1883):
        self.broker_address = broker_address
        self.broker_port = broker_port
        self.client = None
        self.running = True
        
        # État des capteurs (conditions réalistes)
        self.temperature = 22.0
        self.humidity = 65.0
        self.light_intensity = 500.0
        self.soil_ph = 6.8
        self.precipitation = 0.0
        self.days_since_planting = 45
        
    def setup_mqtt(self):
        """Configure la connexion MQTT"""
        print("[*] Configuration de la connexion MQTT...")
        
        self.client = mqtt.Client(client_id="AgricultureSensor")
        
        # Callbacks
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_publish = self.on_publish
        
        try:
            self.client.connect(self.broker_address, self.broker_port, keepalive=60)
            self.client.loop_start()
            print(f"[✓] Connexion MQTT établie: {self.broker_address}:{self.broker_port}")
            return True
        except Exception as e:
            print(f"[-] Erreur MQTT: {e}")
            return False
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback de connexion"""
        if rc == 0:
            print("[✓] Connecté au broker MQTT")
        else:
            print(f"[-] Erreur de connexion: code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback de déconnexion"""
        if rc != 0:
            print(f"[-] Déconnexion inattendue: code {rc}")
    
    def on_publish(self, client, userdata, mid):
        """Callback de publication"""
        pass  # Silencieux par défaut
    
    def simulate_sensor_changes(self):
        """Simule les changements de capteurs avec du réalisme"""
        
        # Variations cycliques (jour/nuit, tendances)
        cycle_time = time.time() % 86400  # Secondes dans une journée
        day_progress = cycle_time / 86400
        
        # Température (varie avec le cycle jour/nuit)
        base_temp = 22
        daily_variation = 8 * np.sin(2 * np.pi * day_progress)
        self.temperature = base_temp + daily_variation + np.random.normal(0, 1)
        self.temperature = np.clip(self.temperature, 5, 40)
        
        # Humidité (inverse à la température, tendance)
        self.humidity = 65 - daily_variation * 0.5 + np.random.normal(0, 2)
        self.humidity = np.clip(self.humidity, 20, 95)
        
        # Luminosité (forte le jour, faible la nuit)
        if 0.25 < day_progress < 0.75:  # Jour
            self.light_intensity = 600 + 300 * np.sin(2 * np.pi * day_progress)
        else:  # Nuit
            self.light_intensity = np.random.uniform(10, 50)
        
        # pH (stable)
        self.soil_ph = 6.8 + np.random.normal(0, 0.1)
        self.soil_ph = np.clip(self.soil_ph, 4.5, 9.0)
        
        # Précipitations (stochastique, rare)
        self.precipitation = max(0, np.random.exponential(1) - 1)
        self.precipitation = np.clip(self.precipitation, 0, 50)
        
        # Jours depuis plantation (augmente lentement)
        self.days_since_planting = 45 + (time.time() % 86400000) / 86400000
    
    def publish_sensor_data(self):
        """Publie les données des capteurs via MQTT"""
        
        sensor_data = {
            'timestamp': datetime.now().isoformat(),
            'temperature_C': float(round(self.temperature, 2)),
            'humidity_percent': float(round(self.humidity, 2)),
            'light_intensity_umol': float(round(self.light_intensity, 2)),
            'soil_ph': float(round(self.soil_ph, 2)),
            'precipitation_mm': float(round(self.precipitation, 2)),
            'days_since_planting': float(round(self.days_since_planting, 1))
        }
        
        # Topics MQTT
        topics = {
            'agriculture/sensors/temperature': sensor_data['temperature_C'],
            'agriculture/sensors/humidity': sensor_data['humidity_percent'],
            'agriculture/sensors/light': sensor_data['light_intensity_umol'],
            'agriculture/sensors/ph': sensor_data['soil_ph'],
            'agriculture/sensors/precipitation': sensor_data['precipitation_mm'],
            'agriculture/sensors/all': json.dumps(sensor_data)
        }
        
        # Publier chaque donnée
        for topic, value in topics.items():
            if isinstance(value, dict):
                payload = json.dumps(value)
            else:
                payload = str(value)
            
            self.client.publish(topic, payload, qos=1)
        
        return sensor_data
    
    def run(self, interval=5):
        """Boucle principale du simulateur"""
        print(f"\n[*] Démarrage de la simulation (interval: {interval}s)")
        print("[*] Appuyez sur Ctrl+C pour arrêter\n")
        
        if not self.setup_mqtt():
            return
        
        try:
            iteration = 0
            while self.running:
                # Simuler les changements de capteurs
                self.simulate_sensor_changes()
                
                # Publier les données
                data = self.publish_sensor_data()
                
                # Afficher
                iteration += 1
                print(f"[{iteration}] {data['timestamp']}")
                print(f"    Temp: {data['temperature_C']:.1f}°C | "
                      f"Humidité: {data['humidity_percent']:.1f}% | "
                      f"Lumière: {data['light_intensity_umol']:.0f} µmol/m²/s | "
                      f"pH: {data['soil_ph']:.2f}")
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n[*] Arrêt du simulateur...")
        finally:
            self.stop()
    
    def stop(self):
        """Arrête le simulateur"""
        self.running = False
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
        print("[✓] Simulateur arrêté")


class MQTTSubscriber:
    """Écoute les messages MQTT"""
    
    def __init__(self, broker_address='localhost', broker_port=1883):
        self.broker_address = broker_address
        self.broker_port = broker_port
        self.client = None
        self.messages_received = 0
        
    def setup_mqtt(self):
        """Configure la connexion MQTT"""
        self.client = mqtt.Client(client_id="AgricultureSubscriber")
        
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        try:
            self.client.connect(self.broker_address, self.broker_port, keepalive=60)
            self.client.loop_start()
            print(f"[✓] Connexion MQTT établie comme subscriber")
            return True
        except Exception as e:
            print(f"[-] Erreur MQTT: {e}")
            return False
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback de connexion"""
        if rc == 0:
            print("[✓] Connecté - subscription à agriculture/sensors/#")
            client.subscribe("agriculture/sensors/#", qos=1)
        else:
            print(f"[-] Erreur de connexion: code {rc}")
    
    def on_message(self, client, userdata, msg):
        """Callback de réception de message"""
        self.messages_received += 1
        
        try:
            # Essayer de décoder comme JSON
            try:
                payload = json.loads(msg.payload.decode())
                print(f"\n[Reçu] {msg.topic}: {payload}")
            except:
                # Sinon afficher comme string
                print(f"\n[Reçu] {msg.topic}: {msg.payload.decode()}")
        except Exception as e:
            print(f"[-] Erreur: {e}")
    
    def run(self):
        """Écoute les messages"""
        print("\n[*] Démarrage du subscriber MQTT")
        print("[*] Appuyez sur Ctrl+C pour arrêter\n")
        
        if not self.setup_mqtt():
            return
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[*] Arrêt du subscriber...")
        finally:
            self.stop()
    
    def stop(self):
        """Arrête le subscriber"""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
        print(f"[✓] Subscriber arrêté ({self.messages_received} messages reçus)")


def main():
    """Script de démonstration"""
    print("\n" + "="*70)
    print("MQTT SIMULATOR - CAPTEURS AGRICOLES")
    print("="*70)
    print("\nUtilisation:")
    print("  python mqtt_simulator.py publisher  - Publier les données")
    print("  python mqtt_simulator.py subscriber - Écouter les données")
    print("\nNote: Assurez-vous que le broker MQTT est accessible sur localhost:1883")
    print("      Vous pouvez utiliser: mosquitto (serveur) ou EMQX")
    print("="*70 + "\n")
    
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
    else:
        mode = 'publisher'
    
    if mode == 'publisher':
        simulator = SensorSimulator()
        simulator.run(interval=5)
    elif mode == 'subscriber':
        subscriber = MQTTSubscriber()
        subscriber.run()
    else:
        print(f"[-] Mode inconnu: {mode}")
        print("    Utilisez 'publisher' ou 'subscriber'")


if __name__ == "__main__":
    main()
