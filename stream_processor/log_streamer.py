import pandas as pd
import sqlite3
import time
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

dataset_path = os.path.join(BASE_DIR, "..", "dataset", "logon.csv")
db_path = os.path.join(BASE_DIR, "..", "database", "monitoring.db")

print("Starting log stream...")

df = pd.read_csv(dataset_path)

for index, row in df.iterrows():

    event = {
        "user": row["user"],
        "pc": row["pc"],
        "activity": row["activity"],
        "date": row["date"]
    }

    print("New Event:", event)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO raw_events (user, pc, activity, date) VALUES (?, ?, ?, ?)",
        (event["user"], event["pc"], event["activity"], event["date"])
    )

    conn.commit()
    conn.close()

    time.sleep(2)