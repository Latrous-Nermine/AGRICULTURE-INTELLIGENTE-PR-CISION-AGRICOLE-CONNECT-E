#!/usr/bin/env python3
"""
Script pour générer et importer le flux Node-RED avec les UI nodes
"""

import json
import uuid
import time
import requests
from pathlib import Path

def generate_node_id():
    """Génère un ID unique pour les nodes"""
    return str(uuid.uuid4())[:12]

def create_nodered_flow():
    """Crée le flux Node-RED avec les gauges"""
    
    # IDs des nodes
    tab_id = generate_node_id()
    group_id = generate_node_id()
    mqtt_id = generate_node_id()
    json_parser_id = generate_node_id()
    func_id = generate_node_id()
    
    # Créer les gauges pour chaque capteur
    gauges = []
    sensors = [
        {"name": "Température", "topic": "temperature_C", "min": 0, "max": 50, "unit": "°C"},
        {"name": "Humidité", "topic": "humidity_percent", "min": 0, "max": 100, "unit": "%"},
        {"name": "Lumière", "topic": "light_intensity_lux", "min": 0, "max": 100000, "unit": "lux"},
        {"name": "pH", "topic": "soil_pH", "min": 0, "max": 14, "unit": ""},
        {"name": "Pluie", "topic": "rainfall_mm", "min": 0, "max": 100, "unit": "mm"},
        {"name": "Jours", "topic": "days_count", "min": 0, "max": 365, "unit": "j"},
    ]
    
    nodes = []
    x_pos = 100
    
    for i, sensor in enumerate(sensors):
        gauge_id = generate_node_id()
        gauges.append({
            "id": gauge_id,
            "type": "ui_gauge",
            "z": group_id,
            "name": sensor["name"],
            "group": group_id,
            "order": i,
            "width": 6,
            "height": 5,
            "gtype": "gage",
            "title": sensor["name"],
            "units": sensor["unit"],
            "min": sensor["min"],
            "max": sensor["max"],
            "seg1": "",
            "seg2": "",
            "diff": False,
            "joel": True,
            "gain": 1,
            "setp": 0,
            "sizeThumb": 80,
            "className": "",
            "style": "",
            "front": False,
            "back": False,
            "symbol": sensor["unit"],
            "outputs": 0,
            "fxSize": 0.75,
            "x": x_pos,
            "y": 300 + (i * 120),
            "wires": []
        })
        x_pos += 200
    
    # Node MQTT d'entrée
    mqtt_node = {
        "id": mqtt_id,
        "type": "mqtt in",
        "z": tab_id,
        "name": "MQTT Input",
        "topic": "agriculture/sensors/all",
        "qos": "2",
        "datatype": "auto",
        "broker": "",
        "nl": False,
        "rap": True,
        "rh": 0,
        "x": 100,
        "y": 100,
        "wires": [[json_parser_id]]
    }
    
    # Node JSON Parser
    json_node = {
        "id": json_parser_id,
        "type": "json",
        "z": tab_id,
        "name": "JSON Parser",
        "property": "payload",
        "action": "auto",
        "pretty": False,
        "x": 250,
        "y": 100,
        "wires": [[func_id]]
    }
    
    # Node Function pour extraire les capteurs
    func_code = """// Extraire les valeurs des capteurs
let msg1 = {payload: msg.payload.temperature_C};
let msg2 = {payload: msg.payload.humidity_percent};
let msg3 = {payload: msg.payload.light_intensity_lux};
let msg4 = {payload: msg.payload.soil_pH};
let msg5 = {payload: msg.payload.rainfall_mm};
let msg6 = {payload: msg.payload.days_count};

return [msg1, msg2, msg3, msg4, msg5, msg6];"""

    func_node = {
        "id": func_id,
        "type": "function",
        "z": tab_id,
        "name": "Extract Sensors",
        "func": func_code,
        "outputs": 6,
        "noerr": 0,
        "initialize": "",
        "finalize": "",
        "libs": [],
        "x": 400,
        "y": 100,
        "wires": [
            [gauges[0]["id"]],
            [gauges[1]["id"]],
            [gauges[2]["id"]],
            [gauges[3]["id"]],
            [gauges[4]["id"]],
            [gauges[5]["id"]]
        ]
    }
    
    # Groupe UI
    group_node = {
        "id": group_id,
        "type": "ui_group",
        "z": tab_id,
        "name": "Capteurs Agricoles",
        "page": tab_id,
        "order": 1,
        "disp": True,
        "width": 12,
        "collapse": False,
        "className": ""
    }
    
    # Onglet UI
    tab_node = {
        "id": tab_id,
        "type": "ui_tab",
        "z": "",
        "name": "Agriculture",
        "icon": "dashboard",
        "disp": True,
        "order": 1
    }
    
    # Assembler le flux
    flow = {
        "flows": [tab_node, group_node, mqtt_node, json_node, func_node] + gauges
    }
    
    return flow

def save_flow(flow, filename="nodered_flow.json"):
    """Sauvegarde le flux dans un fichier"""
    with open(filename, 'w') as f:
        json.dump(flow, f, indent=2)
    print(f"✓ Flux sauvegardé: {filename}")

def import_flow_to_nodered(flow_data):
    """Importe le flux dans Node-RED via l'API"""
    try:
        # Récupérer les flows existants d'abord
        response = requests.get("http://localhost:1880/api/flows", timeout=5)
        if response.status_code != 200:
            print(f"✗ Impossible de se connecter à Node-RED (code: {response.status_code})")
            return False
        
        # Importer les nouveaux flows
        headers = {"Content-Type": "application/json"}
        response = requests.post(
            "http://localhost:1880/api/flows",
            json=flow_data,
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            print("✓ Flux importé dans Node-RED!")
            return True
        else:
            print(f"✗ Erreur lors de l'import (code: {response.status_code})")
            print(f"  Réponse: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Impossible de se connecter à Node-RED")
        print("  Assurez-vous que Node-RED est actif sur http://localhost:1880")
        return False
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def main():
    print("\n" + "="*70)
    print("  🔧 SETUP NODE-RED - GÉNÉRATION ET IMPORT DU FLUX")
    print("="*70 + "\n")
    
    # Générer le flux
    print("1️⃣  Génération du flux...")
    flow = create_nodered_flow()
    save_flow(flow)
    
    # Attendre un peu
    time.sleep(1)
    
    # Importer dans Node-RED
    print("\n2️⃣  Import dans Node-RED...")
    if import_flow_to_nodered(flow):
        print("\n✓ SUCCÈS!")
        print("\n📋 Prochaines étapes:")
        print("  1. Allez sur http://localhost:1880")
        print("  2. Cliquez le bouton 'Déployer' (RED en haut à droite)")
        print("  3. Allez sur http://localhost:1880/ui")
        print("  4. Les gauges devraient s'afficher!")
    else:
        print("\n⚠ PLAN B: Import manuel")
        print("  1. Allez sur http://localhost:1880")
        print("  2. Menu (☰) → Import")
        print("  3. Sélectionnez le fichier: nodered_flow.json")
        print("  4. Cliquez 'Import'")
        print("  5. Cliquez 'Déployer'")
        print("  6. Allez sur http://localhost:1880/ui")

if __name__ == "__main__":
    main()
