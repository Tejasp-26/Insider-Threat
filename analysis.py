import pandas as pd

# Load logon data
logon = pd.read_csv("dataset/logon.csv")

# Convert date column to datetime
logon['date'] = pd.to_datetime(logon['date'], format="%m/%d/%Y %H:%M:%S")

# Extract date only (without time)
logon['day'] = logon['date'].dt.date

# Extract hour
logon['hour'] = logon['date'].dt.hour

# Keep only Logon events
logon_only = logon[logon['activity'] == 'Logon']

# After-hours flag (before 8 AM or after 6 PM)
logon_only['after_hours'] = ((logon_only['hour'] < 8) | (logon_only['hour'] > 18)).astype(int)

# Weekend flag
logon_only['weekend'] = logon_only['date'].dt.weekday >= 5

# Aggregate per user per day
login_features = logon_only.groupby(['user', 'day']).agg(
    total_logins=('activity', 'count'),
    after_hours_logins=('after_hours', 'sum'),
    weekend_login=('weekend', 'max')
).reset_index()

print(login_features.head())

# ---------------- FILE FEATURES ---------------- #

file_data = pd.read_csv("dataset/file.csv")

# Convert date
file_data['date'] = pd.to_datetime(file_data['date'], format="%m/%d/%Y %H:%M:%S")

# Extract day
file_data['day'] = file_data['date'].dt.date

# Aggregate activity counts
file_features = file_data.groupby(['user', 'day']).agg(
    file_open_count=('activity', lambda x: (x == 'File Open').sum()),
    file_write_count=('activity', lambda x: (x == 'File Write').sum()),
    file_copy_count=('activity', lambda x: (x == 'File Copy').sum()),
    file_delete_count=('activity', lambda x: (x == 'File Delete').sum()),
    writes_to_usb=('to_removable_media', 'sum'),
    reads_from_usb=('from_removable_media', 'sum')
).reset_index()

print("\nFile Features:")
print(file_features.head())

# ---------------- MERGE FEATURES ---------------- #

# Merge login and file features
behavior_data = pd.merge(login_features, file_features, 
                         on=['user', 'day'], 
                         how='outer')

# Replace NaN with 0
behavior_data.fillna(0, inplace=True)

print("\nMerged Behavioral Data:")
print(behavior_data.head())
print("\nShape:", behavior_data.shape)

behavior_data['weekend_login'] = behavior_data['weekend_login'].astype(int)

# ---------------- RISK SCORING ENGINE ---------------- #

# Initialize risk score
behavior_data['risk_score'] = 0

# Add risk rules
behavior_data.loc[behavior_data['after_hours_logins'] > 0, 'risk_score'] += 2
behavior_data.loc[behavior_data['weekend_login'] == 1, 'risk_score'] += 2
behavior_data.loc[behavior_data['file_copy_count'] > 10, 'risk_score'] += 3
behavior_data.loc[behavior_data['writes_to_usb'] > 0, 'risk_score'] += 4
behavior_data.loc[behavior_data['file_delete_count'] > 20, 'risk_score'] += 2

# Create label
behavior_data['label'] = (behavior_data['risk_score'] >= 5).astype(int)

print("\nRisk Engine Output:")
print(behavior_data[['user','day','risk_score','label']].head())


# ---------------- ML PREPARATION ---------------- #

from sklearn.model_selection import train_test_split

# Convert weekend_login to int
behavior_data['weekend_login'] = behavior_data['weekend_login'].astype(int)

# Select features
feature_columns = [
    'total_logins',
    'after_hours_logins',
    'weekend_login',
    'file_open_count',
    'file_write_count',
    'file_copy_count',
    'file_delete_count',
    'writes_to_usb',
    'reads_from_usb'
]

X = behavior_data[feature_columns]
y = behavior_data['label']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("\nTraining set shape:", X_train.shape)
print("Test set shape:", X_test.shape)

# ---------------- IMPROVED MODEL (BALANCED) ---------------- #

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

model = LogisticRegression(max_iter=1000, class_weight='balanced')

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\nBalanced Model Accuracy:", accuracy_score(y_test, y_pred))
print("\nBalanced Classification Report:\n")
print(classification_report(y_test, y_pred))

# ---------------- SAVE MODEL ---------------- #

import joblib

# Save trained model
joblib.dump(model, "models/insider_threat_model.pkl")

# Save feature column order
joblib.dump(feature_columns, "models/feature_columns.pkl")

print("\nModel and feature columns saved successfully.")