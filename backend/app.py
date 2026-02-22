from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import numpy as np
import os

app = Flask(__name__)
CORS(app)

# ---------------- LOAD MODEL ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(BASE_DIR, "..", "models", "insider_threat_model.pkl")
feature_path = os.path.join(BASE_DIR, "..", "models", "feature_columns.pkl")

model = joblib.load(model_path)
feature_columns = joblib.load(feature_path)


# ---------------- ROUTES ---------------- #

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        # Validate input
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Ensure all required features exist
        for col in feature_columns:
            if col not in data:
                return jsonify({"error": f"Missing feature: {col}"}), 400

        # Extract in correct order
        input_data = [data[col] for col in feature_columns]
        input_array = np.array(input_data).reshape(1, -1)

        prediction = model.predict(input_array)[0]
        probability = model.predict_proba(input_array)[0][1]

        return jsonify({
            "prediction": int(prediction),
            "risk_probability": float(probability)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- RUN SERVER ---------------- #

if __name__ == "__main__":
    app.run(debug=True)