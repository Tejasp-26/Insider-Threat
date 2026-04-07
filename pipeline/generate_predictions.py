import pandas as pd
import joblib
import sqlite3
import os

# Load model and features
model = joblib.load("models/insider_threat_model.pkl")
feature_columns = joblib.load("models/feature_columns.pkl")

# Recreate behavior dataset (same logic from analysis)
print("Loading logon data...")
logon = pd.read_csv("dataset/logon.csv")
logon['date'] = pd.to_datetime(logon['date'], format="%m/%d/%Y %H:%M:%S")
logon['day'] = logon['date'].dt.date
logon['hour'] = logon['date'].dt.hour

logon_only = logon[logon['activity'] == 'Logon']
logon_only['after_hours'] = ((logon_only['hour'] < 8) | (logon_only['hour'] > 18)).astype(int)
logon_only['weekend'] = logon_only['date'].dt.weekday >= 5

login_features = logon_only.groupby(['user', 'day']).agg(
    total_logins=('activity', 'count'),
    after_hours_logins=('after_hours', 'sum'),
    weekend_login=('weekend', 'max')
).reset_index()

print("Loading file data...")
file_data = pd.read_csv("dataset/file.csv")
file_data['date'] = pd.to_datetime(file_data['date'], format="%m/%d/%Y %H:%M:%S")
file_data['day'] = file_data['date'].dt.date

file_features = file_data.groupby(['user', 'day']).agg(
    file_open_count=('activity', lambda x: (x == 'File Open').sum()),
    file_write_count=('activity', lambda x: (x == 'File Write').sum()),
    file_copy_count=('activity', lambda x: (x == 'File Copy').sum()),
    file_delete_count=('activity', lambda x: (x == 'File Delete').sum()),
    writes_to_usb=('to_removable_media', 'sum'),
    reads_from_usb=('from_removable_media', 'sum')
).reset_index()

print("Merging features...")
behavior_data = pd.merge(login_features, file_features, on=['user', 'day'], how='outer')
behavior_data.fillna(0, inplace=True)
behavior_data['weekend_login'] = behavior_data['weekend_login'].astype(int)

# Predict
print("Running predictions...")
X = behavior_data[feature_columns]
behavior_data['prediction'] = model.predict(X)
behavior_data['probability'] = model.predict_proba(X)[:, 1]

# Create SQLite DB
db_path = "database/monitoring.db"
conn = sqlite3.connect(db_path)

print("Saving to database...")
behavior_data.to_sql("user_risk", conn, if_exists="replace", index=False)

conn.close()

print("Monitoring database created successfully.")