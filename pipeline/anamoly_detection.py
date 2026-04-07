import pandas as pd
import os
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

features_path = os.path.join(BASE_DIR, "..", "outputs", "user_features.csv")
nlp_path = os.path.join(BASE_DIR, "..", "outputs", "nlp_scores.csv")
output_path = os.path.join(BASE_DIR, "..", "outputs", "user_anomaly_scores.csv")

features = pd.read_csv(features_path)
nlp = pd.read_csv(nlp_path)

data = pd.merge(features, nlp, on='user')

X = data.drop(columns=['user'])

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = IsolationForest(contamination=0.1, random_state=42)
model.fit(X_scaled)

data['anomaly_raw'] = model.decision_function(X_scaled)
data['anomaly_label'] = model.predict(X_scaled)
data['anomaly_score'] = -data['anomaly_raw']

data.to_csv(output_path, index=False)

print("\nAnomaly Detection Completed\n")
print(data[['user', 'anomaly_score']].head())