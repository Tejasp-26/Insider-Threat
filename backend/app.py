from flask import Flask, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import os

# ---------------- INITIALIZE APP ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

CORS(app)

# ---------------- LOAD FINAL RISK DATA ---------------- #

DATA_PATH = os.path.join(BASE_DIR, "final_risk_scores.csv")

def load_data():
    return pd.read_csv(DATA_PATH)


# ---------------- ROUTES ---------------- #

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- DASHBOARD APIs ---------------- #

@app.route("/api/overview")
def overview():
    df = load_data()

    return jsonify({
        "total_users": int(len(df)),
        "high_risk": int((df['risk_level'] == 'High').sum()),
        "medium_risk": int((df['risk_level'] == 'Medium').sum()),
        "low_risk": int((df['risk_level'] == 'Low').sum()),
        "avg_risk": round(float(df['risk_score'].mean()), 3)
    })


@app.route("/api/top_users")
def top_users():
    df = load_data()

    top = df.sort_values(by='risk_score', ascending=False).head(20)

    return top[['user', 'risk_score', 'risk_level', 'reason']].to_json(orient='records')


@app.route("/api/risk_distribution")
def risk_distribution():
    df = load_data()

    counts = df['risk_level'].value_counts()

    return jsonify({
        "High": int(counts.get('High', 0)),
        "Medium": int(counts.get('Medium', 0)),
        "Low": int(counts.get('Low', 0))
    })


# ---------------- USER DETAIL (ENHANCED) ---------------- #

@app.route("/api/user/<user_id>")
def user_details(user_id):
    df = load_data()

    user = df[df['user'] == user_id]

    if user.empty:
        return jsonify({"error": "User not found"}), 404

    # Extract values
    risk = float(user['risk_score'].values[0])
    reason = str(user['reason'].values[0])
    level = str(user['risk_level'].values[0])

    # Create synthetic timeline (for charts)
    data = [
        {
            "day": f"Day {i+1}",
            "probability": round(risk * (0.8 + i * 0.05), 3),
            "file_copy_count": int(risk * 50 + i * 5),
            "usb_writes": int(risk * 30 + i * 3),
            "reason": reason,
            "risk_level": level
        }
        for i in range(5)
    ]

    return jsonify(data)


@app.route("/user/<user_id>")
def user_page(user_id):
    return render_template("user.html", user_id=user_id)


# ---------------- ALERT SYSTEM ---------------- #

@app.route("/api/alerts")
def alerts():
    df = load_data()

    # If no High → take top risky users
    high_risk = df[df['risk_level'] == 'High']

    if high_risk.empty:
        high_risk = df.sort_values(by='risk_score', ascending=False).head(5)

    return high_risk[['user', 'risk_score', 'reason']].to_json(orient='records')

@app.route("/api/insights")
def insights():
    df = load_data()

    if df.empty:
        return jsonify({
            "top_user": "N/A",
            "reason": "No data available"
        })

    top = df.sort_values(by='risk_score', ascending=False).iloc[0]

    return jsonify({
        "top_user": top['user'],
        "reason": top['reason']
    })

# ---------------- RUN SERVER ---------------- #

if __name__ == "__main__":
    app.run(debug=True)