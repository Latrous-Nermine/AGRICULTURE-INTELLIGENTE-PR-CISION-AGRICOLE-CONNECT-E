#!/usr/bin/env python3
"""
Script pour visualiser les données MQTT en temps réel
"""

import paho.mqtt.client as mqtt
import json
import time
from datetime import datetime

class MQTTListener:
    def __init__(self, broker="localhost", port=1883):
        self.broker = broker
        self.port = port
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.message_count = 0
        self.last_data = {}
        
    def on_connect(self, client, userdata, flags, rc):
        """Callback connexion"""
        if rc == 0:
            print("✅ Connecté au broker MQTT!")
            print(f"   Host: {self.broker}:{self.port}")
            client.subscribe("agriculture/sensors/all")
            print("   📡 Abonné à: agriculture/sensors/all")
        else:
            print(f"❌ Erreur connexion (code: {rc})")
    
    def on_message(self, client, userdata, msg):
        """Callback message reçu"""
        self.message_count += 1
        
        try:
            payload = json.loads(msg.payload.decode())
            self.last_data = payload
            
            # Afficher les données
            self.display_message(payload)
            
        except json.JSONDecodeError:
            print(f"❌ JSON invalide: {msg.payload}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    def display_message(self, data):
        """Affiche les données de manière lisible"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Nettoyer l'écran et afficher
        print(f"\n{'='*70}")
        print(f"  📊 MESSAGE #{self.message_count} - {timestamp}")
        print(f"{'='*70}")
        
        for key, value in data.items():
            # Formater joliment
            if isinstance(value, float):
                print(f"  {key:.<30} {value:.2f}")
            else:
                print(f"  {key:.<30} {value}")
        
        print(f"{'='*70}")
    
    def run(self):
        """Démarre l'écoute"""
        print("\n" + "="*70)
        print("  🚀 LECTEUR MQTT - DONNÉES EN DIRECT")
        print("="*70 + "\n")
        
        try:
            self.client.connect(self.broker, self.port, keepalive=60)
            self.client.loop_forever()
            
        except ConnectionRefusedError:
            print(f"❌ Impossible de se connecter à {self.broker}:{self.port}")
            print("\n💡 Assurez-vous que:")
            print("   1. Docker est actif")
            print("   2. Mosquitto est démarré: docker compose -f atelier9-cloud/docker-compose.yml up")
            print("   3. Le simulateur MQTT est actif: cd mqtt-simulator && python mqtt_simulator.py publisher")
        except KeyboardInterrupt:
            print("\n\n⏹ Arrêt du lecteur...")
            self.client.disconnect()
            print(f"\n✅ Total messages reçus: {self.message_count}")
            if self.last_data:
                print("📌 Dernières données:")
                for key, value in self.last_data.items():
                    print(f"   {key}: {value}")

if __name__ == "__main__":
    listener = MQTTListener(broker="localhost", port=1883)
    listener.run()
