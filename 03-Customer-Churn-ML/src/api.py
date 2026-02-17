"""
Customer Churn Prediction API
Flask REST API for real-time predictions
"""

from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import os

app = Flask(__name__)

# Load model and feature names
MODEL_PATH = Path('models/churn_model.pkl')
FEATURES_PATH = Path('models/feature_names.pkl')

# Check if model exists, if not generate sample data and train
if not MODEL_PATH.exists():
    print("Model not found. Training model...")
    import model_training
    model_training.main()

model = joblib.load(MODEL_PATH)
feature_names = joblib.load(FEATURES_PATH)


@app.route('/')
def home():
    """API documentation"""
    return jsonify({
        'name': 'Customer Churn Prediction API',
        'version': '1.0',
        'description': 'Predict customer churn using machine learning',
        'endpoints': {
            '/predict': {
                'method': 'POST',
                'description': 'Predict churn for a customer',
                'example_request': {
                    'tenure': 12,
                    'monthly_charges': 70.50,
                    'total_charges': 846.00,
                    'contract_type': 'Month-to-month',
                    'payment_method': 'Electronic check',
                    'internet_service': 'Fiber optic',
                    'tech_support': 'No',
                    'online_security': 'No'
                }
            },
            '/health': {
                'method': 'GET',
                'description': 'Check API health status'
            },
            '/model-info': {
                'method': 'GET',
                'description': 'Get model information'
            }
        }
    })


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    })


@app.route('/model-info')
def model_info():
    """Get model information"""
    return jsonify({
        'model_type': type(model).__name__,
        'features_count': len(feature_names),
        'features': feature_names
    })


@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict customer churn

    Request body (JSON):
    {
        "tenure": 12,
        "monthly_charges": 70.50,
        "total_charges": 846.00,
        "contract_type": "Month-to-month",
        "payment_method": "Electronic check",
        "internet_service": "Fiber optic",
        "tech_support": "No",
        "online_security": "No"
    }

    Response:
    {
        "churn_prediction": "Yes",
        "churn_probability": 0.78,
        "risk_level": "High",
        "confidence": 0.78
    }
    """
    try:
        # Get request data
        data = request.get_json()

        # Validate required fields
        required_fields = ['tenure', 'monthly_charges', 'contract_type',
                          'payment_method', 'internet_service',
                          'tech_support', 'online_security']

        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {missing_fields}'
            }), 400

        # Calculate total_charges if not provided
        if 'total_charges' not in data:
            data['total_charges'] = data['tenure'] * data['monthly_charges']

        # Create DataFrame
        df = pd.DataFrame([data])

        # Preprocess (one-hot encoding)
        categorical_cols = ['contract_type', 'payment_method', 'internet_service',
                           'tech_support', 'online_security']

        for col in categorical_cols:
            df = pd.get_dummies(df, columns=[col], prefix=col, drop_first=True)

        # Align with training features
        for col in feature_names:
            if col not in df.columns:
                df[col] = 0

        df = df[feature_names]

        # Make prediction
        prediction = model.predict(df)[0]
        probability = model.predict_proba(df)[0]

        # Determine risk level
        churn_prob = probability[1]
        if churn_prob >= 0.7:
            risk_level = 'High'
        elif churn_prob >= 0.4:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'

        # Generate recommendations
        recommendations = []
        if data.get('contract_type') == 'Month-to-month':
            recommendations.append('Offer annual contract discount')
        if data.get('tenure', 0) < 12:
            recommendations.append('Implement early customer engagement program')
        if data.get('tech_support') == 'No':
            recommendations.append('Promote tech support package')
        if churn_prob >= 0.5:
            recommendations.append('Priority retention outreach')

        # Return prediction
        return jsonify({
            'success': True,
            'prediction': {
                'churn': 'Yes' if prediction == 1 else 'No',
                'churn_probability': round(float(churn_prob), 3),
                'retention_probability': round(float(probability[0]), 3),
                'risk_level': risk_level,
                'confidence': round(float(max(probability)), 3)
            },
            'insights': {
                'top_risk_factors': get_risk_factors(data),
                'recommendations': recommendations
            },
            'input_data': data
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def get_risk_factors(data):
    """Identify top risk factors for this customer"""
    risk_factors = []

    if data.get('contract_type') == 'Month-to-month':
        risk_factors.append('Month-to-month contract')
    if data.get('tenure', 0) < 12:
        risk_factors.append('New customer (< 1 year)')
    if data.get('monthly_charges', 0) > 80:
        risk_factors.append('High monthly charges')
    if data.get('tech_support') == 'No':
        risk_factors.append('No tech support')
    if data.get('online_security') == 'No':
        risk_factors.append('No online security')

    return risk_factors[:3]  # Return top 3


@app.route('/predict-batch', methods=['POST'])
def predict_batch():
    """Predict churn for multiple customers"""
    try:
        data = request.get_json()
        customers = data.get('customers', [])

        if not customers:
            return jsonify({'error': 'No customers provided'}), 400

        results = []
        for customer in customers:
            # Reuse single prediction logic
            # In production, you'd batch process for efficiency
            customer_result = predict_single(customer)
            results.append(customer_result)

        return jsonify({
            'success': True,
            'predictions': results,
            'total_customers': len(results)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def predict_single(data):
    """Helper function for single prediction"""
    # Simplified version for batch processing
    df = pd.DataFrame([data])

    categorical_cols = ['contract_type', 'payment_method', 'internet_service',
                       'tech_support', 'online_security']

    for col in categorical_cols:
        df = pd.get_dummies(df, columns=[col], prefix=col, drop_first=True)

    for col in feature_names:
        if col not in df.columns:
            df[col] = 0

    df = df[feature_names]

    prediction = model.predict(df)[0]
    probability = model.predict_proba(df)[0]

    return {
        'customer_id': data.get('customer_id', 'N/A'),
        'churn': 'Yes' if prediction == 1 else 'No',
        'probability': round(float(probability[1]), 3)
    }


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'

    print("\n" + "=" * 70)
    print("Customer Churn Prediction API")
    print("=" * 70)
    print(f"\nAPI running at: http://0.0.0.0:{port}")
    print("\nEndpoints:")
    print("  GET  /           - API documentation")
    print("  GET  /health     - Health check")
    print("  GET  /model-info - Model information")
    print("  POST /predict    - Predict single customer")
    print("  POST /predict-batch - Predict multiple customers")
    print("\nPress Ctrl+C to stop")
    print("=" * 70 + "\n")

    app.run(host='0.0.0.0', port=port, debug=debug)
