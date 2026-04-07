import pandas as pd
import os

# ---------------- PATH SETUP ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

logon_path = os.path.join(BASE_DIR, "..", "dataset", "logon.csv")
email_path = os.path.join(BASE_DIR, "..", "dataset", "email.csv")
output_path = os.path.join(BASE_DIR, "..", "outputs", "user_features.csv")

# ---------------- LOAD DATA ---------------- #

logon = pd.read_csv(logon_path)
email = pd.read_csv(email_path)

# ---------------- PROCESS ---------------- #

logon['date'] = pd.to_datetime(logon['date'])
email['date'] = pd.to_datetime(email['date'])

# Total logins
login_count = logon[logon['activity'] == 'Logon'].groupby('user').size()

# Off-hours login
logon['hour'] = logon['date'].dt.hour
off_hours = logon[
    (logon['activity'] == 'Logon') &
    ((logon['hour'] < 8) | (logon['hour'] > 18))
]
off_hours_count = off_hours.groupby('user').size()

# Email features
email_count = email.groupby('user').size()
attachment_count = email[email['attachments'].notna()].groupby('user').size()

email['external'] = ~email['to'].str.contains('@dtaa.com', na=False)
external_email_count = email[email['external']].groupby('user').size()

# ---------------- BUILD FEATURES ---------------- #

features = pd.DataFrame({
    'login_count': login_count,
    'off_hours_logins': off_hours_count,
    'email_count': email_count,
    'attachment_count': attachment_count,
    'external_email_count': external_email_count
}).fillna(0).reset_index()

# ---------------- SAVE ---------------- #

features.to_csv(output_path, index=False)

print("\nFeature Engineering Done\n")
print(features.head())