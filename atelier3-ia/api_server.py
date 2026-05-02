"""
ATELIER 3 - API FLASK POUR PRÉDICTIONS EN TEMPS RÉEL
=====================================================

API REST pour:
- Faire des prédictions sur de nouvelles données agricoles
- Intégration avec MQTT/Node-RED
- Endpoints: /predict, /health, /model-info
"""

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
import os
from datetime import datetime
import json
import base64
from io import BytesIO
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

app = Flask(__name__)
CORS(app)

# Chemins des modèles
MODEL_CLF_PATH = 'models/model_irrigation.joblib'
MODEL_REG_PATH = 'models/model_yield.joblib'
SCALER_PATH = 'models/scaler.joblib'

# Variables globales
clf_model = None
reg_model = None
scaler = None  # ✓ NOUVEAU
feature_names = None
dataset_stats = None
dataset_df = None
predictions_history = []  # Stockage de l'historique des prédictions

# Features attendues dans les prédictions
EXPECTED_FEATURES = [
    'temperature_C', 'humidity_percent', 'light_intensity_umol',
    'soil_ph', 'days_since_planting', 'precipitation_mm'
]


def load_models():
    """Charge les modèles ML et les données"""
    global clf_model, reg_model, scaler, feature_names, dataset_stats, dataset_df
    
    try:
        if os.path.exists(MODEL_CLF_PATH) and os.path.exists(MODEL_REG_PATH):
            clf_model = joblib.load(MODEL_CLF_PATH)
            reg_model = joblib.load(MODEL_REG_PATH)
            
            # Charger le scaler s'il existe
            if os.path.exists(SCALER_PATH):
                scaler = joblib.load(SCALER_PATH)
            else:
                print("[-] ⚠️  Scaler non trouvé! Prédictions non normalisées.")
            
            feature_names = EXPECTED_FEATURES
            
            # Charger les données du dataset
            if os.path.exists('data/dataset_agricole.csv'):
                dataset_df = pd.read_csv('data/dataset_agricole.csv')
                dataset_stats = {
                    'total_samples': len(dataset_df),
                    'features': list(dataset_df.columns),
                    'mean_values': dataset_df.describe().to_dict(),
                    'irrigation_ratio': (dataset_df['irrigation_needed'].sum() / len(dataset_df) * 100) if 'irrigation_needed' in dataset_df.columns else 0
                }
            
            print("[✓] Modèles et données chargés avec succès")
            return True
        else:
            print("[-] Modèles non trouvés. Exécutez d'abord main.py")
            return False
    except Exception as e:
        print(f"[-] Erreur lors du chargement des modèles: {e}")
        return False


@app.route('/health', methods=['GET'])
def health():
    """Endpoint de vérification de santé"""
    status = 'healthy' if clf_model is not None else 'unhealthy'
    return jsonify({
        'status': status,
        'timestamp': datetime.now().isoformat(),
        'models_loaded': clf_model is not None
    }), 200 if status == 'healthy' else 503


@app.route('/', methods=['GET'])
def dashboard():
    """Page de dashboard dynamique"""
    html_template = '''
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🌾 Agriculture Intelligente - Dashboard</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1400px;
                margin: 0 auto;
            }
            
            header {
                text-align: center;
                color: white;
                margin-bottom: 40px;
            }
            
            header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            
            header p {
                font-size: 1.1em;
                opacity: 0.9;
            }
            
            .grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }
            
            .card {
                background: white;
                border-radius: 10px;
                padding: 25px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            }
            
            .card h2 {
                color: #667eea;
                margin-bottom: 15px;
                font-size: 1.2em;
            }
            
            .stat-value {
                font-size: 2.5em;
                font-weight: bold;
                color: #764ba2;
                margin: 15px 0;
            }
            
            .stat-label {
                color: #666;
                font-size: 0.9em;
            }
            
            .chart-container {
                background: white;
                border-radius: 10px;
                padding: 25px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                margin-bottom: 20px;
                position: relative;
                height: 400px;
            }
            
            .predict-section {
                background: white;
                border-radius: 10px;
                padding: 25px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            }
            
            .predict-section h2 {
                color: #667eea;
                margin-bottom: 20px;
            }
            
            .form-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 20px;
            }
            
            .form-group {
                display: flex;
                flex-direction: column;
            }
            
            label {
                margin-bottom: 5px;
                color: #333;
                font-weight: 600;
                font-size: 0.9em;
            }
            
            input {
                padding: 10px;
                border: 2px solid #ddd;
                border-radius: 5px;
                font-size: 1em;
            }
            
            input:focus {
                outline: none;
                border-color: #667eea;
            }
            
            button {
                padding: 12px 30px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 1em;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
            }
            
            button:hover {
                opacity: 0.9;
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
            }
            
            .result {
                background: #f8f9fa;
                border-left: 4px solid #667eea;
                padding: 20px;
                border-radius: 5px;
                margin-top: 20px;
                display: none;
            }
            
            .result.show {
                display: block;
            }
            
            .result-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
            }
            
            .result-item {
                background: white;
                padding: 15px;
                border-radius: 5px;
                border-left: 4px solid #667eea;
            }
            
            .result-label {
                color: #666;
                font-size: 0.9em;
            }
            
            .result-value {
                font-size: 1.5em;
                font-weight: bold;
                color: #667eea;
                margin-top: 5px;
            }
            
            .recommendation {
                background: #d4edda;
                border-left: 4px solid #4caf50;
                color: #155724;
                padding: 15px;
                border-radius: 5px;
                margin-top: 15px;
                font-weight: 500;
            }
            
            .recommendation.warning {
                background: #fff3e0;
                border-left-color: #ff9800;
                color: #e65100;
            }
            
            .status {
                text-align: center;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
                display: none;
            }
            
            .status.show {
                display: block;
            }
            
            .status.success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            
            .status.error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            
            .status.loading {
                background: #cfe2ff;
                color: #084298;
                border: 1px solid #b6d4fe;
            }
            
            .two-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                margin-bottom: 20px;
            }
            
            @media (max-width: 1024px) {
                .two-grid {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>🌾 Agriculture Intelligente</h1>
                <p>Dashboard de Prédiction en Temps Réel</p>
            </header>
            
            <!-- Statistiques du Dataset -->
            <div class="grid" id="statsGrid">
                <div class="card">
                    <h2>📊 Dataset</h2>
                    <div class="stat-value" id="totalSamples">-</div>
                    <div class="stat-label">Échantillons</div>
                </div>
                <div class="card">
                    <h2>💧 Irrigation</h2>
                    <div class="stat-value" id="irrigationRatio">-</div>
                    <div class="stat-label">% nécessaire</div>
                </div>
                <div class="card">
                    <h2>🌡️ Température Moy.</h2>
                    <div class="stat-value" id="avgTemp">-</div>
                    <div class="stat-label">°C</div>
                </div>
                <div class="card">
                    <h2>💨 Humidité Moy.</h2>
                    <div class="stat-value" id="avgHumidity">-</div>
                    <div class="stat-label">%</div>
                </div>
            </div>
            
            <!-- Graphiques -->
            <div class="two-grid">
                <div class="chart-container">
                    <canvas id="tempChart"></canvas>
                </div>
                <div class="chart-container">
                    <canvas id="humidityChart"></canvas>
                </div>
            </div>
            
            <!-- Section Prédiction -->
            <div class="predict-section">
                <h2>🔮 Prédiction en Temps Réel</h2>
                
                <div class="form-grid">
                    <div class="form-group">
                        <label for="temp">Température (°C)</label>
                        <input type="number" id="temp" value="22" step="0.1">
                    </div>
                    <div class="form-group">
                        <label for="humidity">Humidité (%)</label>
                        <input type="number" id="humidity" value="65" step="0.1">
                    </div>
                    <div class="form-group">
                        <label for="light">Intensité lumineuse (µmol/m²/s)</label>
                        <input type="number" id="light" value="500" step="1">
                    </div>
                    <div class="form-group">
                        <label for="ph">pH du sol</label>
                        <input type="number" id="ph" value="6.8" step="0.1">
                    </div>
                    <div class="form-group">
                        <label for="days">Jours depuis plantation</label>
                        <input type="number" id="days" value="45" step="1">
                    </div>
                    <div class="form-group">
                        <label for="precip">Précipitations (mm)</label>
                        <input type="number" id="precip" value="2.5" step="0.1">
                    </div>
                </div>
                
                <button onclick="predict()">Prédire</button>
                
                <div id="status" class="status"></div>
                
                <div id="result" class="result">
                    <h3 style="color: #667eea; margin-bottom: 15px;">Résultats de la Prédiction</h3>
                    <div class="result-grid">
                        <div class="result-item">
                            <div class="result-label">État d'irrigation</div>
                            <div class="result-value" id="resultIrrigation">-</div>
                        </div>
                        <div class="result-item">
                            <div class="result-label">Probabilité (%)</div>
                            <div class="result-value" id="resultProbability">-</div>
                        </div>
                        <div class="result-item">
                            <div class="result-label">Rendement (kg/ha)</div>
                            <div class="result-value" id="resultYield">-</div>
                        </div>
                        <div class="result-item">
                            <div class="result-label">Confiance (%)</div>
                            <div class="result-value" id="resultConfidence">-</div>
                        </div>
                    </div>
                    <div id="resultRecommendation" class="recommendation"></div>
                </div>
            </div>
        </div>
        
        <script>
            let tempChart, humidityChart;
            let refreshInterval;
            
            // Charger les données au démarrage
            window.addEventListener('load', async () => {
                await loadDashboardData();
                // Raffraîchir toutes les 2 secondes
                refreshInterval = setInterval(updatePredictionsData, 2000);
            });
            
            window.addEventListener('beforeunload', () => {
                if (refreshInterval) clearInterval(refreshInterval);
            });
            
            async function loadDashboardData() {
                try {
                    const response = await fetch('/api/dashboard-data');
                    const data = await response.json();
                    
                    // Afficher les statistiques du dataset
                    document.getElementById('totalSamples').textContent = data.stats.total_samples;
                    document.getElementById('irrigationRatio').textContent = data.stats.irrigation_ratio.toFixed(2) + '%';
                    document.getElementById('avgTemp').textContent = data.stats.avg_temperature.toFixed(1);
                    document.getElementById('avgHumidity').textContent = data.stats.avg_humidity.toFixed(1);
                    
                    // Créer les graphiques
                    createTemperatureChart(data.distributions.temperature);
                    createHumidityChart(data.distributions.humidity);
                    
                } catch (error) {
                    console.error('Erreur:', error);
                }
            }
            
            async function updatePredictionsData() {
                try {
                    const response = await fetch('/api/predictions-history');
                    const data = await response.json();
                    
                    if (data.count > 0 && tempChart && humidityChart) {
                        // Mettre à jour les graphiques avec les prédictions en temps réel
                        const temps = data.predictions.map(p => p.temperature_C);
                        const hums = data.predictions.map(p => p.humidity_percent);
                        const labels = data.predictions.map((_, i) => i + 1);
                        
                        tempChart.data.labels = labels;
                        tempChart.data.datasets[0].data = temps;
                        tempChart.data.datasets[0].label = `Prédictions Température (${data.count})`;
                        tempChart.update('none');
                        
                        humidityChart.data.labels = labels;
                        humidityChart.data.datasets[0].data = hums;
                        humidityChart.data.datasets[0].label = `Prédictions Humidité (${data.count})`;
                        humidityChart.update('none');
                    }
                } catch (error) {
                    // Silencieux pour les appels répétitifs
                }
            }
            
            function createTemperatureChart(data) {
                const ctx = document.getElementById('tempChart').getContext('2d');
                tempChart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            label: 'Température (°C)',
                            data: data.values,
                            borderColor: '#FF6B6B',
                            backgroundColor: 'rgba(255, 107, 107, 0.1)',
                            tension: 0.3,
                            fill: true,
                            pointRadius: 3,
                            pointBackgroundColor: '#FF6B6B'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        animation: {
                            duration: 0
                        },
                        plugins: {
                            title: {
                                display: true,
                                text: 'Données en Temps Réel - Température'
                            }
                        },
                        scales: {
                            y: {
                                min: 0,
                                max: 45
                            }
                        }
                    }
                });
            }
            
            function createHumidityChart(data) {
                const ctx = document.getElementById('humidityChart').getContext('2d');
                humidityChart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            label: 'Humidité (%)',
                            data: data.values,
                            borderColor: '#4ECDC4',
                            backgroundColor: 'rgba(78, 205, 196, 0.1)',
                            tension: 0.3,
                            fill: true,
                            pointRadius: 3,
                            pointBackgroundColor: '#4ECDC4'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        animation: {
                            duration: 0
                        },
                        plugins: {
                            title: {
                                display: true,
                                text: 'Données en Temps Réel - Humidité'
                            }
                        },
                        scales: {
                            y: {
                                min: 0,
                                max: 100
                            }
                        }
                    }
                });
            }
            
            function showStatus(message, type) {
                const status = document.getElementById('status');
                status.textContent = message;
                status.className = `status show ${type}`;
            }
            
            async function predict() {
                const data = {
                    temperature_C: parseFloat(document.getElementById('temp').value),
                    humidity_percent: parseFloat(document.getElementById('humidity').value),
                    light_intensity_umol: parseFloat(document.getElementById('light').value),
                    soil_ph: parseFloat(document.getElementById('ph').value),
                    days_since_planting: parseInt(document.getElementById('days').value),
                    precipitation_mm: parseFloat(document.getElementById('precip').value)
                };
                
                showStatus('Chargement...', 'loading');
                
                try {
                    const response = await fetch('/predict', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(data)
                    });
                    
                    if (!response.ok) {
                        throw new Error(`Erreur HTTP: ${response.status}`);
                    }
                    
                    const result = await response.json();
                    
                    document.getElementById('resultIrrigation').textContent = 
                        result.prediction.irrigation_needed ? '✓ OUI' : '✗ NON';
                    
                    document.getElementById('resultProbability').textContent = 
                        (result.prediction.irrigation_probability * 100).toFixed(2);
                    
                    document.getElementById('resultYield').textContent = 
                        result.prediction.predicted_yield_kg_per_ha.toFixed(0);
                    
                    document.getElementById('resultConfidence').textContent = 
                        (result.prediction.confidence_score * 100).toFixed(2);
                    
                    const recDiv = document.getElementById('resultRecommendation');
                    recDiv.textContent = result.recommendation;
                    recDiv.className = result.prediction.irrigation_needed ? 'recommendation warning' : 'recommendation';
                    
                    document.getElementById('result').classList.add('show');
                    showStatus('✓ Prédiction réussie! Graphiques mis à jour...', 'success');
                    
                    // Mettre à jour les graphiques immédiatement
                    await updatePredictionsData();
                    
                    setTimeout(() => {
                        document.getElementById('status').className = 'status';
                    }, 3000);
                    
                } catch (error) {
                    showStatus('✗ Erreur: ' + error.message, 'error');
                    console.error('Erreur:', error);
                }
            }
        </script>
    </body>
    </html>
    '''
    return render_template_string(html_template)


@app.route('/api/dashboard-data', methods=['GET'])
def dashboard_data():
    """Fournit les données pour le dashboard"""
    if dataset_df is None or dataset_stats is None:
        return jsonify({'error': 'Données non disponibles'}), 503
    
    try:
        # Statistiques descriptives
        stats = {
            'total_samples': int(dataset_stats['total_samples']),
            'irrigation_ratio': float(dataset_stats['irrigation_ratio']),
            'avg_temperature': float(dataset_df['temperature_C'].mean()),
            'avg_humidity': float(dataset_df['humidity_percent'].mean()),
            'avg_yield': float(dataset_df['yield_kg_per_ha'].mean()),
        }
        
        # Distributions (échantillonner chaque 5ème valeur pour les graphiques)
        temp_values = dataset_df['temperature_C'].values[::5].tolist()
        humidity_values = dataset_df['humidity_percent'].values[::5].tolist()
        
        distributions = {
            'temperature': {
                'labels': list(range(len(temp_values))),
                'values': temp_values
            },
            'humidity': {
                'labels': list(range(len(humidity_values))),
                'values': humidity_values
            }
        }
        
        return jsonify({
            'stats': stats,
            'distributions': distributions
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erreur: {str(e)}'}), 500


@app.route('/api/predictions-history', methods=['GET'])
def get_predictions_history():
    """Retourne l'historique des prédictions faites"""
    try:
        if not predictions_history:
            return jsonify({
                'predictions': [],
                'count': 0,
                'stats': {
                    'avg_temperature': 0,
                    'avg_humidity': 0,
                    'irrigation_count': 0,
                    'avg_yield': 0
                }
            }), 200
        
        # Calculer les statistiques de l'historique
        temps = [p['temperature_C'] for p in predictions_history]
        hums = [p['humidity_percent'] for p in predictions_history]
        yields = [p['predicted_yield_kg_per_ha'] for p in predictions_history]
        irrigation_count = sum(1 for p in predictions_history if p['irrigation_needed'])
        
        stats = {
            'avg_temperature': np.mean(temps) if temps else 0,
            'avg_humidity': np.mean(hums) if hums else 0,
            'irrigation_count': irrigation_count,
            'avg_yield': np.mean(yields) if yields else 0,
            'total_predictions': len(predictions_history)
        }
        
        return jsonify({
            'predictions': predictions_history,
            'count': len(predictions_history),
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erreur: {str(e)}'}), 500



@app.route('/model-info', methods=['GET'])
def model_info():
    """Informations sur le modèle"""
    if clf_model is None:
        return jsonify({'error': 'Modèles non chargés'}), 503
    
    return jsonify({
        'model_type': 'Random Forest',
        'classification_model': 'RandomForestClassifier (Irrigation)',
        'regression_model': 'RandomForestRegressor (Yield)',
        'expected_features': EXPECTED_FEATURES,
        'number_of_features': len(EXPECTED_FEATURES),
        'output_variables': {
            'irrigation_needed': 'boolean',
            'irrigation_probability': 'float (0-1)',
            'predicted_yield_kg_per_ha': 'float'
        }
    }), 200


@app.route('/predict', methods=['POST'])
def predict():
    """
    Endpoint de prédiction
    
    Input JSON:
    {
        "temperature_C": 22.5,
        "humidity_percent": 65.0,
        "light_intensity_umol": 450,
        "soil_ph": 6.8,
        "days_since_planting": 45,
        "precipitation_mm": 3.5
    }
    """
    if clf_model is None or reg_model is None:
        return jsonify({'error': 'Modèles non chargés'}), 503
    
    try:
        data = request.get_json()
        
        # Valider les données
        if not data:
            return jsonify({'error': 'Aucune donnée fournie'}), 400
        
        # Vérifier les features
        missing_features = [f for f in EXPECTED_FEATURES if f not in data]
        if missing_features:
            return jsonify({
                'error': f'Features manquantes: {missing_features}',
                'expected_features': EXPECTED_FEATURES
            }), 400
        
        # Construire le vecteur de features dans le bon ordre
        X = pd.DataFrame([{feature: data[feature] for feature in EXPECTED_FEATURES}])
        
        # ⚠️ NORMALISER les features (IMPORTANT!)
        if scaler is not None:
            X_normalized = pd.DataFrame(
                scaler.transform(X),
                columns=EXPECTED_FEATURES
            )
        else:
            X_normalized = X
        
        # Faire les prédictions sur les données NORMALISÉES
        irrigation_pred = clf_model.predict(X_normalized)[0]
        irrigation_proba = clf_model.predict_proba(X_normalized)[0]
        yield_pred = reg_model.predict(X_normalized)[0]
        
        # Validation des limites réalistes
        if yield_pred < 0:
            yield_pred = 0
        if yield_pred > 15000:
            yield_pred = 15000
        
        # Construire la réponse
        response = {
            'prediction': {
                'irrigation_needed': bool(irrigation_pred),
                'irrigation_probability': float(irrigation_proba[1]),
                'predicted_yield_kg_per_ha': float(yield_pred),
                'confidence_score': float(max(irrigation_proba))
            },
            'input_data': data,
            'timestamp': datetime.now().isoformat(),
            'recommendation': generate_recommendation(
                irrigation_pred, 
                data.get('temperature_C', 22),
                data.get('humidity_percent', 65)
            )
        }
        
        # Stocker dans l'historique (garder seulement les 500 dernières prédictions)
        prediction_record = {
            'timestamp': response['timestamp'],
            'temperature_C': data['temperature_C'],
            'humidity_percent': data['humidity_percent'],
            'irrigation_needed': bool(irrigation_pred),
            'irrigation_probability': float(irrigation_proba[1]),
            'predicted_yield_kg_per_ha': float(yield_pred),
            'confidence_score': float(max(irrigation_proba))
        }
        predictions_history.append(prediction_record)
        if len(predictions_history) > 500:
            predictions_history.pop(0)
        
        return jsonify(response), 200
        
    except ValueError as e:
        return jsonify({'error': f'Erreur de validation: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Erreur interne: {str(e)}'}), 500


@app.route('/predict-batch', methods=['POST'])
def predict_batch():
    """
    Endpoint pour prédictions en batch
    
    Input JSON:
    {
        "samples": [
            {feature_1: value_1, ...},
            {feature_1: value_1, ...},
            ...
        ]
    }
    """
    if clf_model is None or reg_model is None:
        return jsonify({'error': 'Modèles non chargés'}), 503
    
    try:
        data = request.get_json()
        samples = data.get('samples', [])
        
        if not samples or len(samples) == 0:
            return jsonify({'error': 'Aucun échantillon fourni'}), 400
        
        if len(samples) > 1000:
            return jsonify({'error': 'Trop d\'échantillons (max 1000)'}), 400
        
        # Préparer les données
        X_batch = []
        for sample in samples:
            missing = [f for f in EXPECTED_FEATURES if f not in sample]
            if missing:
                return jsonify({'error': f'Features manquantes dans un échantillon'}), 400
            
            X_batch.append([sample[f] for f in EXPECTED_FEATURES])
        
        X_batch = np.array(X_batch)
        
        # ⚠️ NORMALISER les features (IMPORTANT!)
        if scaler is not None:
            X_batch = scaler.transform(X_batch)
        
        # Prédictions sur les données NORMALISÉES
        irrigation_preds = clf_model.predict(X_batch)
        irrigation_probas = clf_model.predict_proba(X_batch)
        yield_preds = reg_model.predict(X_batch)
        
        # Construire les résultats
        predictions = []
        for i, sample in enumerate(samples):
            predictions.append({
                'sample_index': i,
                'irrigation_needed': bool(irrigation_preds[i]),
                'irrigation_probability': float(irrigation_probas[i][1]),
                'predicted_yield_kg_per_ha': float(yield_preds[i])
            })
        
        return jsonify({
            'predictions': predictions,
            'number_of_samples': len(samples),
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erreur: {str(e)}'}), 500


def generate_recommendation(irrigation_needed, temperature, humidity):
    """Génère une recommandation basée sur la prédiction"""
    if irrigation_needed:
        if temperature > 28:
            return "⚠️ Irrigation URGENTE - Température élevée"
        elif humidity < 40:
            return "⚠️ Irrigation recommandée - Humidité basse"
        else:
            return "💧 Irrigation nécessaire"
    else:
        return "✓ Pas d'irrigation nécessaire - Conditions bonnes"


@app.route('/features', methods=['GET'])
def get_features():
    """Retourne les features attendues et leurs plages"""
    return jsonify({
        'features': {
            'temperature_C': {
                'description': 'Température en Celsius',
                'min': 5,
                'max': 40,
                'optimal_range': [20, 25],
                'unit': '°C'
            },
            'humidity_percent': {
                'description': 'Humidité relative',
                'min': 20,
                'max': 95,
                'optimal_range': [60, 80],
                'unit': '%'
            },
            'light_intensity_umol': {
                'description': 'Intensité lumineuse',
                'min': 0,
                'max': 1000,
                'optimal_range': [400, 1000],
                'unit': 'µmol/m²/s'
            },
            'soil_ph': {
                'description': 'pH du sol',
                'min': 4.5,
                'max': 9.0,
                'optimal_range': [6.0, 7.5],
                'unit': 'pH'
            },
            'days_since_planting': {
                'description': 'Jours depuis la plantation',
                'min': 0,
                'max': 180,
                'unit': 'jours'
            },
            'precipitation_mm': {
                'description': 'Précipitations quotidiennes',
                'min': 0,
                'max': 50,
                'unit': 'mm'
            }
        }
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Gestion des erreurs 404"""
    return jsonify({
        'error': 'Endpoint non trouvé',
        'available_endpoints': [
            '/health - Vérification de santé',
            '/model-info - Informations sur le modèle',
            '/features - Features attendues',
            '/predict - Prédiction simple',
            '/predict-batch - Prédictions en batch'
        ]
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Gestion des erreurs 500"""
    return jsonify({'error': 'Erreur interne du serveur'}), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("DÉMARRAGE DE L'API FLASK - AGRICULTURE INTELLIGENTE")
    print("="*70)
    
    # Charger les modèles
    if load_models():
        print("\n[✓] Modèles chargés avec succès")
        print("\nEndpoints disponibles:")
        print("  GET  /health - Vérification de santé")
        print("  GET  /model-info - Informations sur le modèle")
        print("  GET  /features - Features et plages")
        print("  POST /predict - Prédiction simple")
        print("  POST /predict-batch - Prédictions en batch")
        print("\nExemple curl:")
        print('  curl -X POST http://localhost:5000/predict \\')
        print('    -H "Content-Type: application/json" \\')
        print('    -d \'{"temperature_C": 22, "humidity_percent": 65, ...}\'')
        print("\n" + "="*70 + "\n")
        
        # Lancer le serveur
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        print("[-] Impossible de charger les modèles")
        exit(1)
