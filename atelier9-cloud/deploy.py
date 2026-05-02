"""
SCRIPT DE DÉPLOIEMENT CLOUD
============================

Automatise le déploiement de l'infrastructure IoT:
- Vérifie les prérequis
- Lance les containers Docker
- Configure les services
- Teste la connectivité
"""

import subprocess
import time
import requests
import sys
import os


class CloudDeployment:
    """Gère le déploiement Cloud"""
    
    def __init__(self):
        self.docker_installed = False
        self.docker_compose_installed = False
        
    def check_requirements(self):
        """Vérifie les prérequis"""
        print("\n[*] Vérification des prérequis...")
        
        # Vérifier Docker
        try:
            subprocess.run(['docker', '--version'], capture_output=True, check=True)
            print("[✓] Docker installé")
            self.docker_installed = True
        except:
            print("[-] Docker non installé")
            print("    Téléchargez depuis: https://www.docker.com")
            return False
        
        # Vérifier Docker Compose
        try:
            subprocess.run(['docker-compose', '--version'], capture_output=True, check=True)
            print("[✓] Docker Compose installé")
            self.docker_compose_installed = True
        except:
            print("[-] Docker Compose non installé")
            print("    Exécutez: pip install docker-compose")
            return False
        
        return True
    
    def start_services(self, docker_compose_file='docker-compose.yml'):
        """Démarre les services Docker"""
        print("\n[*] Démarrage des services Docker...")
        
        if not os.path.exists(docker_compose_file):
            print(f"[-] Fichier {docker_compose_file} non trouvé")
            return False
        
        try:
            # Arrêter les services existants
            subprocess.run(['docker-compose', '-f', docker_compose_file, 'down'], 
                         capture_output=True)
            time.sleep(2)
            
            # Démarrer les services
            print("[*] Démarrage des containers...")
            subprocess.run(['docker-compose', '-f', docker_compose_file, 'up', '-d'],
                         check=True)
            
            print("[✓] Services lancés")
            return True
        except Exception as e:
            print(f"[-] Erreur: {e}")
            return False
    
    def wait_for_services(self, timeout=300):
        """Attend que les services soient prêts"""
        print("\n[*] Attente du démarrage des services (timeout: {timeout}s)...")
        
        services = {
            'ThingsBoard': 'http://localhost:8080/api/user/auth/check',
            'Node-RED': 'http://localhost:1880',
            'Grafana': 'http://localhost:3000',
            'InfluxDB': 'http://localhost:8086'
        }
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            ready_count = 0
            
            for service_name, url in services.items():
                try:
                    response = requests.get(url, timeout=5)
                    if response.status_code < 500:
                        print(f"[✓] {service_name} prêt")
                        ready_count += 1
                except:
                    print(f"[-] {service_name} pas encore prêt...")
            
            if ready_count == len(services):
                print("\n[✓] Tous les services sont prêts!")
                return True
            
            time.sleep(10)
        
        print(f"[-] Timeout: les services n'ont pas démarré en {timeout}s")
        return False
    
    def setup_mosquitto_config(self):
        """Configure le broker Mosquitto"""
        print("\n[*] Configuration de Mosquitto...")
        
        mosquitto_config = """# Default config for mosquitto

# Listen on all interfaces
listener 1883
protocol mqtt

# WebSocket listener
listener 9001
protocol websockets

# Authentication (optionnel)
# allow_anonymous true

# Persistence
persistence true
persistence_location /mosquitto/data/

# Logging
log_dest file /mosquitto/log/mosquitto.log
log_dest stdout

# Maximum number of connections
max_connections -1
"""
        
        os.makedirs('mosquitto/config', exist_ok=True)
        with open('mosquitto/config/mosquitto.conf', 'w') as f:
            f.write(mosquitto_config)
        
        print("[✓] Configuration Mosquitto créée")
    
    def display_access_info(self):
        """Affiche les informations d'accès aux services"""
        print("\n" + "="*70)
        print("SERVICES ACCESSIBLES")
        print("="*70)
        
        services = {
            'ThingsBoard': {
                'url': 'http://localhost:8080',
                'login': 'tenant@thingsboard.io',
                'password': 'tenant',
                'description': 'Plateforme IoT principale'
            },
            'Node-RED': {
                'url': 'http://localhost:1880',
                'description': 'Orchestration et flux de travail'
            },
            'Grafana': {
                'url': 'http://localhost:3000',
                'login': 'admin',
                'password': 'admin',
                'description': 'Dashboards avancés'
            },
            'InfluxDB': {
                'url': 'http://localhost:8086',
                'login': 'admin',
                'password': 'admin123',
                'description': 'Base de données temporelles'
            },
            'MQTT Broker': {
                'host': 'localhost',
                'port': '1883',
                'description': 'Broker MQTT pour IoT'
            }
        }
        
        for service_name, info in services.items():
            print(f"\n{service_name}:")
            for key, value in info.items():
                if key != 'description':
                    print(f"  {key}: {value}")
            print(f"  → {info['description']}")
    
    def deploy(self):
        """Lance le déploiement complet"""
        print("\n" + "="*70)
        print("DÉPLOIEMENT CLOUD - AGRICULTURE INTELLIGENTE")
        print("="*70)
        
        # Vérifier les prérequis
        if not self.check_requirements():
            print("\n[-] Prérequis non satisfaits")
            return False
        
        # Configurer Mosquitto
        self.setup_mosquitto_config()
        
        # Démarrer les services
        if not self.start_services():
            print("\n[-] Erreur lors du démarrage des services")
            return False
        
        # Attendre que les services soient prêts
        if not self.wait_for_services():
            print("\n[-] Erreur: services non prêts")
            return False
        
        # Afficher les informations
        self.display_access_info()
        
        print("\n" + "="*70)
        print("DÉPLOIEMENT COMPLÉTÉ AVEC SUCCÈS!")
        print("="*70)
        
        return True
    
    def stop_services(self, docker_compose_file='docker-compose.yml'):
        """Arrête les services Docker"""
        print("\n[*] Arrêt des services...")
        
        try:
            subprocess.run(['docker-compose', '-f', docker_compose_file, 'down'],
                         check=True)
            print("[✓] Services arrêtés")
            return True
        except Exception as e:
            print(f"[-] Erreur: {e}")
            return False


def main():
    """Script principal"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Déploie l\'infrastructure Cloud pour Agriculture Intelligente'
    )
    parser.add_argument('action', 
                       choices=['deploy', 'stop', 'status'],
                       help='Action à effectuer')
    parser.add_argument('--compose-file', 
                       default='docker-compose.yml',
                       help='Fichier docker-compose à utiliser')
    
    args = parser.parse_args()
    
    deployment = CloudDeployment()
    
    if args.action == 'deploy':
        success = deployment.deploy()
        sys.exit(0 if success else 1)
    elif args.action == 'stop':
        success = deployment.stop_services(args.compose_file)
        sys.exit(0 if success else 1)
    elif args.action == 'status':
        print("\n[*] Vérification du statut des services...")
        deployment.display_access_info()


if __name__ == "__main__":
    main()
