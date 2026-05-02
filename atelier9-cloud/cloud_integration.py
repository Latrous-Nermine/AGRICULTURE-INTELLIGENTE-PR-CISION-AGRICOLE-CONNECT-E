"""
ATELIER 9 - ARCHITECTURE CLOUD ET DÉPLOIEMENT
==============================================

Ce module configure et déploie l'architecture IoT dans le Cloud:
- Intégration ThingsBoard
- Envoi de données via MQTT
- Création de dashboards
- Alertes et notifications
"""

import paho.mqtt.client as mqtt
import json
import time
import requests
from datetime import datetime
import threading


class ThingsBoardConnector:
    """Connecte à ThingsBoard et gère les dispositifs IoT"""
    
    def __init__(self, thingsboard_url='http://localhost:8080', 
                 mqtt_broker='localhost', mqtt_port=1883):
        self.thingsboard_url = thingsboard_url
        self.mqtt_broker = mqtt_broker
        self.mqtt_port = mqtt_port
        self.client = None
        self.device_token = None
        self.device_name = 'Agricultural_Field_01'
        
    def get_or_create_device(self, username='tenant@thingsboard.io', 
                            password='tenant'):
        """Crée ou récupère un dispositif dans ThingsBoard"""
        print(f"[*] Configuration du dispositif ThingsBoard...")
        
        try:
            # Authentification
            login_url = f"{self.thingsboard_url}/api/auth/login"
            login_data = {'username': username, 'password': password}
            
            response = requests.post(login_url, json=login_data)
            if response.status_code != 200:
                print(f"[-] Erreur d'authentification: {response.status_code}")
                return False
            
            auth_token = response.json().get('token')
            headers = {'X-Authorization': f'Bearer {auth_token}'}
            
            # Créer le dispositif
            device_url = f"{self.thingsboard_url}/api/device"
            device_data = {
                'name': self.device_name,
                'type': 'agricultureSensor',
                'description': 'Capteurs agricoles pour irrigation et rendement'
            }
            
            headers['Content-Type'] = 'application/json'
            response = requests.post(device_url, json=device_data, headers=headers)
            
            if response.status_code == 200:
                device = response.json()
                device_id = device.get('id', {}).get('id')
                print(f"[✓] Dispositif créé: {device_id}")
                
                # Obtenir le token du dispositif
                credentials_url = f"{self.thingsboard_url}/api/device/{device_id}/credentials"
                response = requests.get(credentials_url, headers=headers)
                
                if response.status_code == 200:
                    credentials = response.json()
                    self.device_token = credentials.get('credentialsId')
                    print(f"[✓] Token obtenu: {self.device_token}")
                    return True
            else:
                print(f"[-] Erreur création dispositif: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"[-] Erreur: {e}")
            return False
    
    def connect_mqtt(self):
        """Connecte au broker MQTT pour ThingsBoard"""
        print(f"[*] Connexion au broker MQTT...")
        
        self.client = mqtt.Client(client_id=self.device_name)
        
        # Username est le device token
        self.client.username_pw_set(self.device_token, password="")
        
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        
        try:
            self.client.connect(self.mqtt_broker, self.mqtt_port, keepalive=60)
            self.client.loop_start()
            print(f"[✓] Connecté au broker MQTT")
            return True
        except Exception as e:
            print(f"[-] Erreur MQTT: {e}")
            return False
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback de connexion"""
        if rc == 0:
            print("[✓] Connecté au broker MQTT ThingsBoard")
        else:
            print(f"[-] Erreur de connexion: code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback de déconnexion"""
        if rc != 0:
            print(f"[-] Déconnexion inattendue: code {rc}")
    
    def send_telemetry(self, data):
        """Envoie la télémétrie à ThingsBoard"""
        if self.client is None:
            print("[-] Non connecté à MQTT")
            return False
        
        # Format ThingsBoard: v1/devices/me/telemetry
        payload = {
            'ts': int(time.time() * 1000),
            'values': data
        }
        
        try:
            self.client.publish('v1/devices/me/telemetry', json.dumps(payload), qos=1)
            return True
        except Exception as e:
            print(f"[-] Erreur publication: {e}")
            return False
    
    def send_attributes(self, attributes):
        """Envoie les attributs du dispositif"""
        if self.client is None:
            return False
        
        try:
            self.client.publish('v1/devices/me/attributes', json.dumps(attributes), qos=1)
            return True
        except Exception as e:
            print(f"[-] Erreur publication: {e}")
            return False


class CloudDataProcessor:
    """Traite les données dans le Cloud"""
    
    @staticmethod
    def calculate_irrigation_recommendation(temperature, humidity, 
                                           soil_ph, precipitation):
        """Calcule la recommandation d'irrigation"""
        score = 0
        
        # Score basé sur l'humidité (facteur principal)
        if humidity < 40:
            score += 40
        elif humidity < 50:
            score += 20
        elif humidity < 60:
            score += 10
        
        # Score basé sur la température
        if temperature > 28:
            score += 30
        elif temperature > 25:
            score += 15
        
        # Score basé sur les précipitations
        if precipitation < 1:
            score += 20
        elif precipitation < 5:
            score += 10
        
        # Score basé sur le pH
        if soil_ph < 6.0 or soil_ph > 7.5:
            score += 10
        
        # Déterminer la recommandation
        if score >= 60:
            return {'action': 'URGENT_IRRIGATION', 'score': score}
        elif score >= 40:
            return {'action': 'RECOMMENDED_IRRIGATION', 'score': score}
        elif score >= 20:
            return {'action': 'MONITOR', 'score': score}
        else:
            return {'action': 'NO_ACTION', 'score': score}
    
    @staticmethod
    def detect_anomalies(current_data, historical_avg):
        """Détecte les anomalies dans les données"""
        anomalies = []
        
        for key in current_data:
            if key in historical_avg:
                current = current_data[key]
                avg = historical_avg[key]
                std = historical_avg.get(f'{key}_std', abs(avg) * 0.2)
                
                if abs(current - avg) > 3 * std:
                    anomalies.append({
                        'parameter': key,
                        'current_value': current,
                        'expected_avg': avg,
                        'std_dev': std,
                        'deviation': abs(current - avg) / std if std > 0 else 0
                    })
        
        return anomalies
    
    @staticmethod
    def estimate_yield(temperature, humidity, light_intensity, 
                      soil_ph, days_since_planting):
        """Estime le rendement agricole"""
        # Basé sur le modèle ML
        yield_base = 5000
        
        temp_factor = -100 * (temperature - 22) ** 2
        humid_factor = 50 * (1 - ((humidity - 65) / 40) ** 2)
        light_factor = 2 * light_intensity
        ph_factor = -500 * (soil_ph - 6.5) ** 2
        days_factor = (days_since_planting / 180) * 3000
        
        estimated_yield = yield_base + temp_factor + humid_factor + light_factor + ph_factor + days_factor
        estimated_yield = max(1000, min(12000, estimated_yield))
        
        return estimated_yield


class AlertManager:
    """Gère les alertes et notifications"""
    
    def __init__(self):
        self.alerts = []
        self.alert_rules = {
            'temperature_high': {'threshold': 35, 'severity': 'high'},
            'temperature_low': {'threshold': 5, 'severity': 'high'},
            'humidity_low': {'threshold': 30, 'severity': 'medium'},
            'humidity_high': {'threshold': 90, 'severity': 'low'},
            'ph_abnormal': {'threshold': (5.0, 8.0), 'severity': 'medium'},
        }
    
    def check_alerts(self, sensor_data):
        """Vérifie les conditions d'alerte"""
        triggered_alerts = []
        
        temp = sensor_data.get('temperature_C', 20)
        humidity = sensor_data.get('humidity_percent', 60)
        ph = sensor_data.get('soil_ph', 6.8)
        
        # Température haute
        if temp > self.alert_rules['temperature_high']['threshold']:
            triggered_alerts.append({
                'type': 'TEMPERATURE_HIGH',
                'severity': 'HIGH',
                'value': temp,
                'message': f'⚠️ Température critique: {temp}°C',
                'timestamp': datetime.now().isoformat()
            })
        
        # Température basse
        if temp < self.alert_rules['temperature_low']['threshold']:
            triggered_alerts.append({
                'type': 'TEMPERATURE_LOW',
                'severity': 'HIGH',
                'value': temp,
                'message': f'⚠️ Température trop basse: {temp}°C',
                'timestamp': datetime.now().isoformat()
            })
        
        # Humidité basse
        if humidity < self.alert_rules['humidity_low']['threshold']:
            triggered_alerts.append({
                'type': 'HUMIDITY_LOW',
                'severity': 'MEDIUM',
                'value': humidity,
                'message': f'💧 Humidité critique: {humidity}%',
                'timestamp': datetime.now().isoformat()
            })
        
        # Humidité haute
        if humidity > self.alert_rules['humidity_high']['threshold']:
            triggered_alerts.append({
                'type': 'HUMIDITY_HIGH',
                'severity': 'LOW',
                'value': humidity,
                'message': f'💧 Humidité très élevée: {humidity}%',
                'timestamp': datetime.now().isoformat()
            })
        
        # pH anormal
        ph_min, ph_max = self.alert_rules['ph_abnormal']['threshold']
        if ph < ph_min or ph > ph_max:
            triggered_alerts.append({
                'type': 'PH_ABNORMAL',
                'severity': 'MEDIUM',
                'value': ph,
                'message': f'⚠️ pH du sol anormal: {ph}',
                'timestamp': datetime.now().isoformat()
            })
        
        return triggered_alerts


def main():
    """Démonstration d'utilisation"""
    print("\n" + "="*70)
    print("ATELIER 9 - ARCHITECTURE CLOUD POUR AGRICULTURE INTELLIGENTE")
    print("="*70)
    
    print("\nComposants intégrés:")
    print("1. ThingsBoard - Plateforme IoT")
    print("2. MQTT - Communication temps réel")
    print("3. Traitement Cloud - Algorithmes ML")
    print("4. Alertes - Notifications automatiques")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
