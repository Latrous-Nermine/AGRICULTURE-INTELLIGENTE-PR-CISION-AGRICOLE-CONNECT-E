#!/usr/bin/env python3
"""
Import du flux via PUT (au lieu de POST)
"""

import json
import requests

print("Chargement du flux...")
with open("nodered_flow.json", 'r') as f:
    flows = json.load(f)

print(f"✓ Flux chargé ({len(flows)} nodes)")

# D'abord récupérer les flows existants
print("\n1. Récupération flows existants...")
try:
    r = requests.get("http://localhost:1880/api/flows", timeout=5)
    print(f"   Status GET: {r.status_code}")
    existing = r.json() if r.status_code == 200 else []
    print(f"   Existing flows: {len(existing)}")
except Exception as e:
    print(f"   Erreur: {e}")
    existing = []

# Combiner les flows
print("\n2. Fusion des flows...")
all_flows = existing + flows
print(f"   Total nodes: {len(all_flows)}")

# Envoyer avec PUT
print("\n3. Envoi via PUT...")
try:
    response = requests.put(
        "http://localhost:1880/api/flows",
        json=all_flows,
        headers={"Content-Type": "application/json"},
        timeout=10
    )
    
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        print("\n✅ IMPORTÉ AVEC SUCCÈS!")
        print("\nAllez sur http://localhost:1880/ui")
    else:
        print(f"   Erreur: {response.text[:300]}")
        
except Exception as e:
    print(f"❌ Erreur: {e}")
