from flask import Flask, request, jsonify, render_template
import joblib
import numpy as np
import os
import sys

# Ensure we can import from current directory
sys.path.append(os.path.dirname(__file__))

# Import feature extractor
try:
    from ml.feature_extractor import get_feature_vector, extract_features
except:
    print("WARNING: Using original feature_extractor")
    from ml.feature_extractor import get_feature_vector

app = Flask(__name__)

# Model and scaler paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, 'ml', 'phishing_model.pkl')
SCALER_PATH = os.path.join(BASE_DIR, 'ml', 'scaler.pkl')


# Global variables
model = None
scaler = None

def load_model():
    """Load the trained model and scaler"""
    global model, scaler
    
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            print(f"✅ Model loaded successfully from {MODEL_PATH}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    else:
        print(f"❌ Model not found at {MODEL_PATH}")
        print("   Please run train_model_improved.py first!")
        return False
    
    # Load scaler if it exists
    if os.path.exists(SCALER_PATH):
        try:
            scaler = joblib.load(SCALER_PATH)
            print(f"✅ Scaler loaded successfully from {SCALER_PATH}")
        except Exception as e:
            print(f"⚠️  Warning: Could not load scaler: {e}")
    else:
        print("ℹ️  No scaler found (this is OK if you didn't use scaling)")
    
    return True

@app.route('/')
def home():
    """Render the main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict if a URL is phishing or legitimate
    
    Expected JSON input:
    {
        "url": "http://example.com"
    }
    
    Returns JSON:
    {
        "url": "http://example.com",
        "result": "Phishing" or "Legitimate",
        "confidence": "95.23",
        "features": {...}
    }
    """
    
    # Check if model is loaded
    if not model:
        success = load_model()
        if not success:
            return jsonify({
                'error': 'Model not available. Please train the model first by running train_model_improved.py'
            }), 500
    
    # Get URL from request
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'No URL provided in request'}), 400
        
    except Exception as e:
        return jsonify({'error': f'Invalid request format: {str(e)}'}), 400
    
    # Extract features and make prediction
    try:
        # Get feature vector
        features = get_feature_vector(url)
        
        # Reshape for prediction (1 sample, n features)
        features_array = np.array(features).reshape(1, -1)
        
        # Apply scaling if scaler exists
        if scaler:
            features_array = scaler.transform(features_array)
        
        # Make prediction
        prediction = model.predict(features_array)[0]
        
        # Get probability/confidence if available
        confidence = 50.0  # Default
        
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(features_array)[0]
            confidence = float(max(proba) * 100)
        
        # Determine result
        result = "Phishing" if prediction == 1 else "Legitimate"
        
        # Get detailed features for display
        try:
            from ml.feature_extractor import extract_features
            detailed_features = extract_features(url)
        except:
            detailed_features = None
        
        # Prepare response
        response = {
            'url': url,
            'result': result,
            'confidence': f"{confidence:.2f}",
            'features': features,
            'feature_details': detailed_features
        }
        
        print(f"Prediction: {url} -> {result} ({confidence:.2f}%)")
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Prediction error for URL '{url}': {e}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'error': f'Error during prediction: {str(e)}',
            'url': url
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    status = {
        'status': 'ok',
        'model_loaded': model is not None,
        'scaler_loaded': scaler is not None
    }
    return jsonify(status)

@app.route('/model-info', methods=['GET'])
def model_info():
    """Get information about the loaded model"""
    if not model:
        return jsonify({'error': 'Model not loaded'}), 500
    
    info = {
        'model_type': type(model).__name__,
        'model_loaded': True
    }
    
    # Add feature importances if available
    if hasattr(model, 'feature_importances_'):
        feature_names = [
            "url_length", "hostname_length", "path_length", "query_length", "tld_length",
            "num_dots", "num_hyphens", "num_underscores", "num_slashes",
            "num_at", "num_qmark", "num_ampersand", "num_percent", "num_equals", "num_digits",
            "has_ip", "is_https", "has_port",
            "subdomain_count", "suspicious_tld", "known_safe_domain",
            "suspicious_keywords", "has_double_slash", "has_repeated_chars", "mixed_case_domain",
            "url_entropy", "hostname_entropy", "path_entropy",
            "digit_ratio", "special_char_ratio", "digit_letter_ratio",
            "num_query_params", "longest_query_value",
            "path_depth", "longest_path_segment",
            "has_misleading_char", "excessive_subdomains", "is_shortened"
        ]
        
        importances = model.feature_importances_
        indices = np.argsort(importances)[::-1][:10]
        
        top_features = [
            {
                'name': feature_names[idx],
                'importance': float(importances[idx])
            }
            for idx in indices
        ]
        
        info['top_features'] = top_features
    
    return jsonify(info)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🛡️  PHISHGUARD AI - STARTING SERVER")
    print("="*80)
    
    # Load model on startup
    load_model()
    
    print("\n📡 Server starting on http://127.0.0.1:5000")
    print("   Press CTRL+C to stop")
    print("="*80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)