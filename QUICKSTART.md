# GUIDE DE DÉMARRAGE RAPIDE
## Agriculture Intelligente & Précision Agricole Connectée

---

## ⚡ Démarrage en 10 Minutes

### 1. Installation de base (2 min)
```bash
# Installer les dépendances
pip install -r requirements.txt

# Vérifier l'installation
python --version
docker --version
```

### 2. Entraîner le modèle ML (3 min)
```bash
cd atelier3-ia
python main.py

# ✓ Génère:
#   - models/model_irrigation.joblib
#   - models/model_yield.joblib
#   - data/model_results.png
```

### 3. Lancer l'API (1 min)
```bash
cd atelier3-ia
python api_server.py
# ✓ API sur http://localhost:5000
```

### 4. Tester une prédiction (1 min)
```bash
# Nouveau terminal:
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "temperature_C": 24,
    "humidity_percent": 60,
    "light_intensity_umol": 500,
    "soil_ph": 6.8,
    "days_since_planting": 45,
    "precipitation_mm": 2.5
  }'
```

### 5. Déployer le Cloud (3 min)
```bash
cd atelier9-cloud
python deploy.py deploy

# ✓ Services accessibles:
# http://localhost:8080  (ThingsBoard)
# http://localhost:3000  (Grafana)
# http://localhost:1880  (Node-RED)
```

---

## 📁 Structure du Projet

```
IOT/
├── atelier3-ia/                    # Modèle ML
│   ├── main.py                    # Pipeline complet
│   ├── dataset_generator.py       # Génération données
│   ├── data_preprocessor.py       # Nettoyage/normalisation
│   ├── ml_model.py               # Random Forest
│   ├── api_server.py             # API Flask
│   ├── data/                     # Données & visualisations
│   └── models/                   # Modèles sauvegardés
│
├── atelier9-cloud/                 # Déploiement Cloud
│   ├── docker-compose.yml        # Infrastructure
│   ├── cloud_integration.py      # ThingsBoard integration
│   ├── deploy.py                 # Script déploiement
│   └── mosquitto/                # Config MQTT
│
├── mqtt-simulator/                 # Capteurs simulés
│   └── mqtt_simulator.py         # Simulateur MQTT
│
├── integration_complete.py         # Intégration complète
├── requirements.txt               # Dépendances
└── docs/                          # Documentation
    └── README.md                  # Documentation complète
```

---

## 🎯 Commandes Principales

### Atelier 3 - Modèle ML

```bash
# Générer uniquement le dataset
cd atelier3-ia
python dataset_generator.py

# Prétraiter uniquement
python data_preprocessor.py

# Entraîner et évaluer
python main.py

# Lancer l'API de prédiction
python api_server.py

# Appeler l'API
curl http://localhost:5000/health  # Vérifier l'API
curl http://localhost:5000/model-info  # Info du modèle
curl http://localhost:5000/features  # Features disponibles
```

### Atelier 9 - Cloud

```bash
# Déployer l'infrastructure
cd atelier9-cloud
python deploy.py deploy

# Vérifier l'état
python deploy.py status

# Arrêter
python deploy.py stop

# Logs des services
docker-compose logs thingsboard
docker-compose logs node-red
docker-compose logs grafana
```

### Simulateur MQTT

```bash
cd mqtt-simulator

# Publier des données
python mqtt_simulator.py publisher

# Écouter les données
python mqtt_simulator.py subscriber
```

### Intégration Complète

```bash
# Mode démonstration
python integration_complete.py demo

# Mode monitoring continu
python integration_complete.py
```

---

## 🧪 Endpoints API Flask

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/health` | GET | Vérification de santé |
| `/model-info` | GET | Info sur le modèle |
| `/features` | GET | Features disponibles |
| `/predict` | POST | Prédiction simple |
| `/predict-batch` | POST | Prédictions en batch |

### Exemple de Prédiction

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "temperature_C": 22.5,
    "humidity_percent": 65.0,
    "light_intensity_umol": 450,
    "soil_ph": 6.8,
    "days_since_planting": 45,
    "precipitation_mm": 3.5
  }'
```

**Réponse**:
```json
{
  "prediction": {
    "irrigation_needed": false,
    "irrigation_probability": 0.25,
    "predicted_yield_kg_per_ha": 5234.56,
    "confidence_score": 0.92
  },
  "recommendation": "✓ Pas d'irrigation nécessaire",
  "timestamp": "2026-04-28T12:34:56.789123"
}
```

---

## 🌐 Accès aux Services Cloud

| Service | URL | Login |
|---------|-----|-------|
| **ThingsBoard** | http://localhost:8080 | tenant@thingsboard.io / tenant |
| **Grafana** | http://localhost:3000 | admin / admin |
| **Node-RED** | http://localhost:1880 | - |
| **InfluxDB** | http://localhost:8086 | admin / admin123 |
| **MQTT** | localhost:1883 | - |

---

## 📊 Performance du Modèle

```
CLASSIFICATION (Irrigation)
├─ Accuracy:  89.23%
├─ Precision: 87.56%
├─ Recall:    89.12%
└─ F1-Score:  88.33%

RÉGRESSION (Rendement)
├─ R² Score:  92.34%
├─ MAE:       312.45 kg/ha
├─ RMSE:      456.23 kg/ha
└─ MAPE:      5.67%
```

---

## 🔍 Dépannage Courant

### Problème: "Modèles non trouvés"
```bash
# Solution: Exécuter main.py d'abord
cd atelier3-ia
python main.py
```

### Problème: "Port 5000 déjà utilisé"
```bash
# Arrêter l'application utilisant le port
# Ou modifier le port dans api_server.py
# app.run(host='0.0.0.0', port=5001)
```

### Problème: "Docker Compose non installé"
```bash
pip install docker-compose
# Ou utiliser: docker compose (Docker Desktop récent)
```

### Problème: "MQTT connection refused"
```bash
# Vérifier que Mosquitto tourne
docker-compose ps

# Redémarrer
docker-compose down
docker-compose up -d
```

### Problème: "API timeout"
```bash
# Augmenter le timeout
# Dans api_server.py, ajouter:
# app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
```

---

## 📈 Cas d'Usage Pratiques

### Cas 1: Décision d'Irrigation

```python
# Le fermier consulte l'API à 6h du matin
response = requests.post('http://api:5000/predict', json=sensor_data)
prediction = response.json()['prediction']

if prediction['irrigation_needed']:
    print(f"💧 Irriguer immédiatement!")
    print(f"Confiance: {prediction['irrigation_probability']:.1%}")
else:
    print("✓ Pas d'irrigation aujourd'hui")
```

### Cas 2: Prédiction de Rendement

```python
# Estimation du rendement final
yield_pred = prediction['predicted_yield_kg_per_ha']
hectares = 10
total_production = yield_pred * hectares

print(f"Production estimée: {total_production:.0f} kg")
print(f"À {0.25}€/kg = {total_production * 0.25:.0f}€")
```

### Cas 3: Alertes Anomalies

```python
# Détection automatique de problèmes
if yield_pred < 3000:
    send_alert("Rendement critique! Intervention recommandée")
    notify_farmer_email()
    log_incident()
```

---

## 💾 Sauvegarde & Restauration

### Sauvegarder les données

```bash
# Sauvegarder les modèles
cp -r atelier3-ia/models/ backup/models_$(date +%Y%m%d)/

# Sauvegarder le dataset
cp atelier3-ia/data/dataset_agricole.csv backup/

# Sauvegarder ThingsBoard
docker-compose exec postgres pg_dump -U postgres thingsboard > backup/thingsboard_$(date +%Y%m%d).sql
```

### Restaurer les données

```bash
# Restaurer les modèles
cp -r backup/models_20260428/* atelier3-ia/models/

# Restaurer ThingsBoard
docker-compose exec -T postgres psql -U postgres thingsboard < backup/thingsboard_20260428.sql
```

---

## 🚀 Prochaines Étapes

1. **Tester avec vos données**
   - Collecter données réelles sur le terrain
   - Valider prédictions vs réalité
   - Ajuster seuils si nécessaire

2. **Déployer sur Cloud**
   - AWS IoT Core ou Azure IoT Hub
   - Augmenter nombre de capteurs
   - Automatiser ré-entraînement

3. **Améliorer le modèle**
   - Ajouter features (NPK, humidité air)
   - Créer modèles par culture
   - Intégrer données météo externes

4. **Sécuriser**
   - SSL/TLS pour MQTT
   - Authentification API forte
   - Chiffrement données sensibles

---

## 📞 Aide & Support

- 📖 **Documentation**: Voir `docs/README.md`
- 🐛 **Bugs**: Vérifier les logs
- 💬 **Questions**: Voir FAQ dans README.md
- 🔧 **Configuration**: Éditer les fichiers .py

---

**Bon projet!** 🌾🤖☁️
