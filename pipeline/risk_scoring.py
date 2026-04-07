import pandas as pd
import os

# ---------------- PATH SETUP (ROBUST) ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

input_path = os.path.join(BASE_DIR, "..", "outputs", "user_anomaly_scores.csv")
output_path = os.path.join(BASE_DIR, "..", "backend", "final_risk_scores.csv")

# ---------------- LOAD DATA ---------------- #

data = pd.read_csv(input_path)

# ---------------- NORMALIZATION ---------------- #

data['off_hours_norm'] = data['off_hours_logins'] / data['off_hours_logins'].max()
data['external_email_norm'] = data['external_email_count'] / data['external_email_count'].max()

# ---------------- RISK SCORE ---------------- #

data['risk_score'] = (
    0.5 * data['anomaly_score'] +
    0.3 * data['off_hours_norm'] +
    0.15 * data['external_email_norm'] +
    0.05 * data['nlp_score']
)

# ---------------- RISK LEVEL ---------------- #

def risk_label(score):
    if score > 0.5:
        return "High"
    elif score > 0.25:
        return "Medium"
    else:
        return "Low"

data['risk_level'] = data['risk_score'].apply(risk_label)

# ---------------- REASON (EXPLAINABILITY) ---------------- #

def get_reason(row):
    reasons = []

    if row['off_hours_norm'] > 0.6:
        reasons.append("High off-hours activity")

    if row['external_email_norm'] > 0.6:
        reasons.append("Frequent external communication")

    if row['nlp_score'] > 0.03:
        reasons.append("Suspicious email content")

    if row['anomaly_score'] > 0.6:
        reasons.append("Anomalous behavior detected")

    return ", ".join(reasons) if reasons else "Normal behavior"

data['reason'] = data.apply(get_reason, axis=1)

# ---------------- SORT ---------------- #

data = data.sort_values(by='risk_score', ascending=False)

# ---------------- SAVE ---------------- #

data.to_csv(output_path, index=False)

# ---------------- PRINT ---------------- #

print("\nTop Risky Users:\n")
print(data[['user', 'risk_score', 'risk_level', 'reason']].head())