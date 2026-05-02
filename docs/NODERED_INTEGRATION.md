"""
NODE-RED INTEGRATION GUIDE
===========================

Guide pour intégrer le système ML avec Node-RED
pour orchestration et workflows complexes
"""

# ============================================================================
# FLUX 1: RECEPTION MQTT → APPEL API ML → THINGSBOARD
# ============================================================================

NODE_RED_FLOW_1 = {
    "id": "mqtt_to_ml_to_thingsboard",
    "label": "MQTT → ML → ThingsBoard",
    "nodes": [
        {
            "id": "mqtt_in",
            "type": "mqtt in",
            "topic": "agriculture/sensors/all",
            "qos": 1,
            "datatype": "json",
            "name": "MQTT Sensors"
        },
        {
            "id": "parse_mqtt",
            "type": "json",
            "action": "obj",
            "pretty": False,
            "name": "Parse JSON"
        },
        {
            "id": "prepare_ml_input",
            "type": "function",
            "func": """
msg.payload = {
    "temperature_C": msg.payload.temperature_C,
    "humidity_percent": msg.payload.humidity_percent,
    "light_intensity_umol": msg.payload.light_intensity_umol,
    "soil_ph": msg.payload.soil_ph,
    "days_since_planting": msg.payload.days_since_planting,
    "precipitation_mm": msg.payload.precipitation_mm
};
return msg;
            """,
            "name": "Prepare ML Input"
        },
        {
            "id": "call_ml_api",
            "type": "http request",
            "method": "POST",
            "url": "http://localhost:5000/predict",
            "headers": {"Content-Type": "application/json"},
            "name": "Call ML API"
        },
        {
            "id": "extract_prediction",
            "type": "function",
            "func": """
var prediction = msg.payload.prediction;
msg.payload = {
    irrigation_needed: prediction.irrigation_needed,
    irrigation_probability: prediction.irrigation_probability,
    predicted_yield_kg_per_ha: prediction.predicted_yield_kg_per_ha,
    confidence_score: prediction.confidence_score,
    timestamp: new Date().getTime()
};
return msg;
            """,
            "name": "Extract Prediction"
        },
        {
            "id": "mqtt_out_thingsboard",
            "type": "mqtt out",
            "topic": "v1/devices/me/telemetry",
            "qos": 1,
            "retain": False,
            "name": "ThingsBoard MQTT"
        }
    ],
    "links": [
        {"source": "mqtt_in", "target": "parse_mqtt"},
        {"source": "parse_mqtt", "target": "prepare_ml_input"},
        {"source": "prepare_ml_input", "target": "call_ml_api"},
        {"source": "call_ml_api", "target": "extract_prediction"},
        {"source": "extract_prediction", "target": "mqtt_out_thingsboard"}
    ]
}

# ============================================================================
# FLUX 2: DETECTION D'ALERTES AVEC LOGIC CONDITIONNEL
# ============================================================================

NODE_RED_FLOW_2 = {
    "id": "alert_detection",
    "label": "Detection d'Alertes",
    "nodes": [
        {
            "id": "mqtt_in_predictions",
            "type": "mqtt in",
            "topic": "v1/devices/me/telemetry",
            "name": "Predictions In"
        },
        {
            "id": "check_alerts",
            "type": "switch",
            "property": "payload.irrigation_probability",
            "rules": [
                {
                    "t": "gt",
                    "v": "0.75",
                    "vt": "num",
                    "output": 0
                }
            ],
            "name": "Check Alert Conditions"
        },
        {
            "id": "create_alert_msg",
            "type": "function",
            "func": """
msg.payload = {
    alert_type: "IRRIGATION_URGENT",
    severity: "HIGH",
    irrigation_probability: msg.payload.irrigation_probability,
    message: "Irrigation URGENTE recommandée",
    timestamp: new Date().toISOString()
};
return msg;
            """,
            "name": "Create Alert Message"
        },
        {
            "id": "send_notification",
            "type": "function",
            "func": """
// Simuler l'envoi de notification
console.log("ALERT:", msg.payload.message);
// Dans production:
// - SMS via Twilio
// - Email via SendGrid
// - Push notification
return msg;
            """,
            "name": "Send Notification"
        },
        {
            "id": "store_alert",
            "type": "http request",
            "method": "POST",
            "url": "http://localhost:8086/write?db=agriculture",
            "name": "Store in InfluxDB"
        }
    ]
}

# ============================================================================
# FLUX 3: AGREGATION ET STATISTIQUES
# ============================================================================

NODE_RED_FLOW_3 = {
    "id": "aggregation_stats",
    "label": "Aggregation & Statistics",
    "description": """
Collecte les données toutes les heures et calcule:
- Moyenne température/humidité
- Min/Max lumière
- Nombre d'alertes
- Tendances
    """
}

# ============================================================================
# EXEMPLE JSON FLOW NODE-RED (À importer)
# ============================================================================

COMPLETE_NODERED_FLOW = {
    "id": "complete_flow",
    "label": "Agriculture Intelligence - Complete Flow",
    "description": "End-to-end flow from MQTT to alerts and dashboards",
    "flow": """
[
    {
        "id": "mqtt_broker_config",
        "type": "mqtt-broker",
        "broker": "localhost",
        "port": 1883,
        "clientid": "NodeRED",
        "usetls": false,
        "compatmode": true
    },
    {
        "id": "http_request_config",
        "type": "http request",
        "method": "POST",
        "url": "http://localhost:5000/predict",
        "timeout": 5000
    },
    {
        "id": "node1",
        "type": "mqtt in",
        "z": "main_flow",
        "name": "Read MQTT",
        "topic": "agriculture/sensors/all",
        "qos": 1,
        "datatype": "json",
        "broker": "mqtt_broker_config",
        "x": 100,
        "y": 100
    },
    {
        "id": "node2",
        "type": "function",
        "z": "main_flow",
        "name": "Format for ML API",
        "func": "msg.payload = {\\n    temperature_C: msg.payload.temperature_C,\\n    humidity_percent: msg.payload.humidity_percent,\\n    light_intensity_umol: msg.payload.light_intensity_umol,\\n    soil_ph: msg.payload.soil_ph,\\n    days_since_planting: msg.payload.days_since_planting,\\n    precipitation_mm: msg.payload.precipitation_mm\\n};\\nreturn msg;",
        "outputs": 1,
        "x": 250,
        "y": 100
    },
    {
        "id": "node3",
        "type": "http request",
        "z": "main_flow",
        "name": "Call ML API",
        "method": "POST",
        "url": "http://localhost:5000/predict",
        "x": 400,
        "y": 100
    },
    {
        "id": "node4",
        "type": "function",
        "z": "main_flow",
        "name": "Extract Predictions",
        "func": "var pred = msg.payload.prediction;\\nmsg.payload = {\\n    irrigation_needed: pred.irrigation_needed,\\n    irrigation_probability: pred.irrigation_probability,\\n    predicted_yield: pred.predicted_yield_kg_per_ha,\\n    timestamp: Date.now()\\n};\\nreturn msg;",
        "x": 550,
        "y": 100
    },
    {
        "id": "node5",
        "type": "switch",
        "z": "main_flow",
        "name": "Alert Check",
        "property": "payload.irrigation_probability",
        "rules": [
            {
                "t": "gt",
                "v": "0.75",
                "vt": "num"
            }
        ],
        "x": 700,
        "y": 100
    },
    {
        "id": "node6",
        "type": "mqtt out",
        "z": "main_flow",
        "name": "Store Telemetry",
        "topic": "v1/devices/me/telemetry",
        "qos": 1,
        "broker": "mqtt_broker_config",
        "x": 700,
        "y": 200
    },
    {
        "id": "node7",
        "type": "debug",
        "z": "main_flow",
        "name": "Alert Debug",
        "x": 850,
        "y": 100
    }
]
    """
}

# ============================================================================
# INSTRUCTIONS D'INSTALLATION
# ============================================================================

INSTALLATION_INSTRUCTIONS = """
1. ACCÉDER À NODE-RED
   URL: http://localhost:1880

2. CRÉER UN NOUVEAU FLOW
   - Click sur "+" en haut
   - Nommer: "Agriculture Intelligence"
   - Click "Create"

3. INSTALLER LES NODES SUPPLÉMENTAIRES
   Menu → Manage Palette → Install
   Installer:
   - node-red-contrib-influxdb
   - node-red-contrib-pushbullet (pour notifications)
   - node-red-dashboard (pour UI)

4. AJOUTER LES NODES
   Palette gauche:
   - Input: mqtt in
   - Function: function
   - Network: http request
   - Output: mqtt out, debug
   - Storage: influxdb

5. CONFIGURER MQTT BROKER
   Double-click sur "mqtt in"
   - Add new mqtt-broker
   - Server: localhost
   - Port: 1883

6. IMPORTER LE FLOW COMPLET
   Import → Clipboard
   Copier/coller le JSON fourni

7. DÉPLOYER
   Button "Deploy" en haut à droite
   Status: "Connected"
"""

# ============================================================================
# EXEMPLE DE FONCTION CUSTOM
# ============================================================================

CUSTOM_FUNCTION_EXAMPLE = """
// FUNCTION: Advanced Alert Logic
// Inputs: msg.payload = prediction
// Outputs: msg with alert data

// Historical data simulation
var history = context.global.get('history') || [];
history.push({
    timestamp: Date.now(),
    irrigation_prob: msg.payload.irrigation_probability,
    yield: msg.payload.predicted_yield
});

// Keep only last 100 records
if (history.length > 100) {
    history.shift();
}
context.global.set('history', history);

// Calculate trend
var recent = history.slice(-10);
var avgProb = recent.reduce((a, b) => a + b.irrigation_prob, 0) / recent.length;
var trend = msg.payload.irrigation_probability - avgProb;

// Alert logic
var alert = null;
if (trend > 0.1) {  // Worsening trend
    alert = {
        type: "TREND_WORSENING",
        severity: "MEDIUM",
        message: "Irrigation trend getting worse"
    };
} else if (msg.payload.irrigation_probability > 0.8) {
    alert = {
        type: "CRITICAL",
        severity: "HIGH",
        message: "URGENT irrigation needed NOW"
    };
}

msg.alert = alert;
msg.trend = trend;
msg.history_avg = avgProb;

return msg;
"""

# ============================================================================
# DASHBOARD NODE-RED UI
# ============================================================================

DASHBOARD_CONFIG = """
Dashboard Node-RED (http://localhost:1880/ui)

Layout:
┌─────────────────────────────────────────┐
│    AGRICULTURE DASHBOARD                │
├─────────────────────────────────────────┤
│                                         │
│ Real-time Sensors:                      │
│ ├─ Temperature: [Gauge 22.5°C]         │
│ ├─ Humidity: [Gauge 65%]               │
│ ├─ pH: [Number 6.8]                    │
│ └─ Light: [Gauge 550 µmol]             │
│                                         │
│ ML Predictions:                         │
│ ├─ Irrigation: [Toggle + %]            │
│ ├─ Yield: [Number kg/ha]               │
│ └─ Confidence: [Gauge]                 │
│                                         │
│ Alerts:                                 │
│ ├─ [Alert List - Dynamic]              │
│ └─ [Chart Timeline]                    │
│                                         │
│ Actions:                                │
│ ├─ [Manual Override]                   │
│ └─ [Trigger Irrigation]                │
│                                         │
└─────────────────────────────────────────┘

Nodes à utiliser:
- ui_gauge (capteurs)
- ui_text (prédictions)
- ui_button (actions)
- ui_chart (alertes)
"""

# ============================================================================
# INTÉGRATION AVEC THINGSBOARD
# ============================================================================

THINGSBOARD_INTEGRATION = """
1. CONFIGURER WEBHOOK DANS THINGSBOARD
   Settings → Webhooks → Create New Webhook
   
   Name: ML Prediction Service
   URL: http://localhost:1880/api/ml-webhook
   Method: POST
   
   Headers:
   - Content-Type: application/json
   
   Body:
   {
     "temperature": ${temperature},
     "humidity": ${humidity},
     "ph": ${ph},
     "light": ${light_intensity}
   }

2. RULE CHAIN DANS THINGSBOARD
   Device Management → Rule Chains
   
   Chain: Agriculture_AI_Pipeline
   
   Nodes:
   ├─ Message Type Router
   ├─ Change: Format for API
   ├─ External API Call (http://localhost:5000/predict)
   ├─ Script: Save Prediction
   ├─ Alarm: Check Thresholds
   └─ Save Telemetry

3. DÉCLENCHER DEPUIS NODE-RED
   Quand alerte détectée:
   POST http://localhost:8080/api/plugins/telemetry/...
   Avec JWT token du device
"""

if __name__ == "__main__":
    print("\n" + "="*70)
    print("NODE-RED INTEGRATION GUIDE")
    print("="*70)
    print("\n" + INSTALLATION_INSTRUCTIONS)
    print("\n" + CUSTOM_FUNCTION_EXAMPLE)
    print("\n" + DASHBOARD_CONFIG)
    print("\n" + THINGSBOARD_INTEGRATION)
