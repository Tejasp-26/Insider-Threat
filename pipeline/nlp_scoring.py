import pandas as pd
import os

# ---------------- PATH SETUP ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

input_path = os.path.join(BASE_DIR, "..", "dataset", "email.csv")
output_path = os.path.join(BASE_DIR, "..", "outputs", "nlp_scores.csv")

# ---------------- LOAD ---------------- #

email = pd.read_csv(input_path)

# ---------------- NLP ---------------- #

keywords = [
    "confidential", "password", "transfer",
    "download", "delete", "sensitive",
    "external", "usb"
]

email['content'] = email['content'].astype(str).str.lower()

def keyword_score(text):
    return sum(word in text for word in keywords)

email['keyword_hits'] = email['content'].apply(keyword_score)

nlp_score = email.groupby('user')['keyword_hits'].mean().reset_index()
nlp_score.columns = ['user', 'nlp_score']

# ---------------- SAVE ---------------- #

nlp_score.to_csv(output_path, index=False)

print("\nNLP Scoring Done\n")
print(nlp_score.head())