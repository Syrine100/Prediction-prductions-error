from flask import Flask, json, request, jsonify, render_template
import pickle
import numpy as np
import pandas as pd
import os
import datetime

app = Flask(__name__)

# Expected features for model input
features = [
    'AutoklavDruck', 'AutoklavTemperatur', 'BlendeKraftlinks', 'BlendeKraftrechts',
    'DisplayHelligkeit', 'DisplayKraft', 'DisplayVakuum', 'ReinraumDisplayDruck',
    'ReinraumDisplayFeucht', 'ReinraumDisplayTemp', 'OCAPresskraft', 'OCAVakuum',
    'ReinraumOnscreenDruck', 'ReinraumOnscreenFeucht', 'ReinraumOnscreenTemp',
    'WaschenLeitwert', 'WaschenTemperatur'
]

# Load models dictionary
with open('models.pkl', 'rb') as f:
    models = pickle.load(f)

print(f"Loaded models for Klasse: {list(models.keys())}")

def filter_features(data_dict):
    """Filter incoming data dict to only include keys present in features list."""
    return {k: data_dict[k] for k in features if k in data_dict}

def make_prediction(Klasse, features_input):
    """Core function for making predictions and logging results."""

    # Filter features
    filtered_features = filter_features(features_input)
    missing_feats = [f for f in features if f not in filtered_features]
    if missing_feats:
        return {'error': f'Missing features: {", ".join(missing_feats)}'}, 400

    try:
        # Use DataFrame to preserve feature names (fix sklearn warning)
        x = pd.DataFrame([filtered_features], columns=features)

        model = models[Klasse]
        pred = model.predict(x)[0]
        class_index = list(model.classes_).index(pred)
        proba = model.predict_proba(x)[0][class_index]

        importances = model.feature_importances_
        feature_importance = sorted(
            zip(features, importances), key=lambda x: x[1], reverse=True
        )[:10]

        # Save prediction log (keep FrontpanelID if present)
        log_file = 'predictions_log.csv'
        log_data = {
            'Klasse': Klasse,
            'prediction': int(pred),
            'probability': float(proba),
            'timestamp': datetime.datetime.now(),
            'FrontpanelID': features_input.get('FrontpanelID', '')
        }
        pd.DataFrame([log_data]).to_csv(
            log_file, mode='a', index=False, header=not os.path.exists(log_file)
        )

        return {
            'prediction': int(pred),
            'probability': float(proba),
            'feature_importances': feature_importance
        }, 200

    except Exception as e:
        return {'error': str(e)}, 500


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json(force=True)
    if not data:
        return jsonify({'error': 'No input data provided'}), 400

    Klasse = data.get('Klasse') or data.get('Klasse')
    if not Klasse:
        return jsonify({'error': 'No Klasse provided'}), 400
    try:
        Klasse = int(Klasse)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid or missing Klasse'}), 400

    if Klasse not in models:
        return jsonify({'error': f'Model for Klasse "{Klasse}" not found'}), 400

    features_input = data.get('features')
    if not features_input:
        return jsonify({'error': 'No features provided'}), 400

    result, status = make_prediction(Klasse, features_input)
    return jsonify(result), status


@app.route('/upload-json', methods=['POST'])
def upload_json():
    Klasse = request.form.get('Klasse')
    file = request.files.get('json_file')

    if not Klasse or not file:
        return jsonify({'error': 'Missing Klasse or file'}), 400

    try:
        features_input = json.load(file)
    except Exception as e:
        return jsonify({'error': f'Error reading JSON file: {e}'}), 400

    try:
        Klasse = int(Klasse)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid Klasse value'}), 400

    if Klasse not in models:
        return jsonify({'error': f'Model for Klasse "{Klasse}" not found'}), 400

    result, status = make_prediction(Klasse, features_input)
    return jsonify(result), status


@app.route('/machine_input', methods=['POST'])
def machine_input():
    data = request.get_json(force=True)
    if not data or 'Klasse' not in data:
        return jsonify({'error': 'Missing "Klasse" or input data'}), 400

    try:
        Klasse = int(data['Klasse'])
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid klasse value'}), 400

    if Klasse not in models:
        return jsonify({'error': f'No model found for klasse "{Klasse}"'}), 400

    result, status = make_prediction(Klasse, data)
    return jsonify(result), status


if __name__ == '__main__':
    print("Starting Flask app...")
    app.run(debug=True)
