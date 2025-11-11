import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import openai

BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

app = Flask(__name__)
CORS(app)

# Load model if exists
model = None
if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
else:
    print("Warning: model.pkl not found. Train the model using train.py before calling /predict")

def predict_range(features_dict):
    global model
    if model is None:
        raise RuntimeError("Model not loaded. Train model first.")
    order = ['speed_kmph','temperature_c','elevation_gain_m','payload_kg','battery_health_pct','hvac_on']
    x = np.array([features_dict.get(k, 0) for k in order], dtype=float).reshape(1, -1)
    pred = model.predict(x)[0]
    return float(pred)

@app.route('/predict', methods=['POST'])
def predict_route():
    try:
        data = request.json
        pred = predict_range(data.get('features', {}))
        return jsonify({'success': True, 'predicted_range_km': pred})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

# Proxy endpoint for OpenAI chat completions
@app.route('/chat', methods=['POST'])
def chat_route():
    try:
        payload = request.json
        prompt = payload.get('prompt', '')
        api_key = os.environ.get('OPENAI_API_KEY')  # server reads user's API key from env
        if not api_key:
            return jsonify({'success': False, 'error': 'OPENAI_API_KEY not set on server.'}), 500
        openai.api_key = api_key
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini", # replace with available model or use "gpt-4o" / "gpt-4" depending on your access
            messages=[
                {"role":"system","content":"You are an assistant that explains EV range predictions clearly and gives tips."},
                {"role":"user","content": prompt}
            ],
            max_tokens=300,
            temperature=0.2,
        )
        text = response['choices'][0]['message']['content']
        return jsonify({'success': True, 'response': text})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
