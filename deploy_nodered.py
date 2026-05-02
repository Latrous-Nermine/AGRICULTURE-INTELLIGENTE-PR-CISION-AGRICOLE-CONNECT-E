#!/usr/bin/env python3
"""
Script pour importer et déployer le flux Node-RED automatiquement
"""

import json
import time
import requests
import sys

def wait_for_nodered(timeout=30):
    """Attendre que Node-RED soit disponible"""
    print("⏳ Attente de Node-RED...")
    start = time.time()
    
    while time.time() - start < timeout:
        try:
            response = requests.get("http://localhost:1880/api/flows", timeout=2)
            if response.status_code == 200:
                print("✓ Node-RED actif!")
                return True
        except:
            pass
        
        time.sleep(1)
    
    print("✗ Node-RED ne répond pas (timeout)")
    return False

def import_and_deploy():
    """Importe et déploie le flux"""
    
    # Charger le flux
    try:
        with open("nodered_flow.json", 'r') as f:
            flow_data = json.load(f)
        print("✓ Flux chargé depuis nodered_flow.json")
    except Exception as e:
        print(f"✗ Erreur lecture fichier: {e}")
        return False
    
    try:
        # ÉTAPE 1: Récupérer les flows actuels
        print("\n1️⃣  Récupération des flows actuels...")
        response = requests.get("http://localhost:1880/api/flows", timeout=5)
        
        if response.status_code != 200:
            print(f"  ✗ Erreur API (code: {response.status_code})")
            return False
        
        current_flows = response.json()
        print(f"  ✓ {len(current_flows)} flows trouvés")
        
        # ÉTAPE 2: Envoyer le nouveau flux
        print("\n2️⃣  Import du nouveau flux...")
        headers = {"Content-Type": "application/json"}
        
        response = requests.post(
            "http://localhost:1880/api/flows",
            json=flow_data,
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            print("  ✓ Flux importé!")
        else:
            print(f"  ✗ Erreur import (code: {response.status_code})")
            print(f"    Réponse: {response.text[:200]}")
            return False
        
        # ÉTAPE 3: Attendre un peu pour que Node-RED traite le flux
        print("\n3️⃣  Traitement du flux...")
        time.sleep(2)
        
        # ÉTAPE 4: Vérifier que le flux est bien présent
        print("\n4️⃣  Vérification...")
        response = requests.get("http://localhost:1880/api/flows", timeout=5)
        
        if response.status_code == 200:
            flows = response.json()
            
            # Chercher les gauges
            gauges = [n for n in flows if n.get("type") == "ui_gauge"]
            mqtt_nodes = [n for n in flows if n.get("type") == "mqtt in"]
            
            print(f"  ✓ Gauges détectées: {len(gauges)}")
            print(f"  ✓ Nodes MQTT détectés: {len(mqtt_nodes)}")
            
            if len(gauges) >= 6 and len(mqtt_nodes) > 0:
                print("\n✅ SUCCÈS - Flux complètement importé!")
                return True
            else:
                print("\n⚠️  Flux incomplet")
                return False
        else:
            print(f"  ✗ Erreur vérification")
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Impossible de se connecter à Node-RED")
        print("   Assurez-vous que Node-RED est actif sur http://localhost:1880")
        return False
    except Exception as e:
        print(f"\n✗ Erreur: {e}")
        return False

def main():
    print("\n" + "="*70)
    print("  🚀 IMPORT AUTOMATIQUE NODE-RED")
    print("="*70 + "\n")
    
    # Étape 1: Attendre Node-RED
    if not wait_for_nodered(timeout=30):
        print("\n💡 Solutions:")
        print("  1. Vérifiez que Docker est actif")
        print("  2. Lancez: docker compose -f atelier9-cloud/docker-compose.yml up -d")
        print("  3. Attendez 10 secondes et relancez ce script")
        sys.exit(1)
    
    # Étape 2: Importer
    time.sleep(2)
    if import_and_deploy():
        print("\n" + "="*70)
        print("  ✅ TABLEAU DE BORD PRÊT!")
        print("="*70)
        print("\n📌 Prochaines étapes:")
        print("  1. Allez sur http://localhost:1880/ui")
        print("  2. Vous devriez voir 6 gauges!")
        print("  3. Les données s'actualisent toutes les 5 secondes")
        print("\n  Si vide → Vérifiez que le simulateur MQTT est actif:")
        print("    cd mqtt-simulator && python mqtt_simulator.py publisher")
        sys.exit(0)
    else:
        print("\n⚠️  Import échoué")
        print("\n💡 PLAN B - Import manuel:")
        print("  1. Allez sur http://localhost:1880")
        print("  2. Menu ☰ → Import")
        print("  3. Collez le contenu de nodered_flow.json")
        print("  4. Cliquez Import")
        print("  5. Cliquez Déployer (bouton RED)")
        print("  6. Allez sur http://localhost:1880/ui")
        sys.exit(1)

if __name__ == "__main__":
    main()
