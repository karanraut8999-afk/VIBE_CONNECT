import pandas as pd
import re
import pickle
import nltk

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score
from nltk.stem import WordNetLemmatizer

# ======================
# NLTK setup
# ======================
nltk.download("wordnet")

print("🔥 RUNNING FINAL FIXED FILE 🔥")

# ======================
# LOAD DATASET (DO NOT TRUST HEADER)
# ======================
# Read raw file first
df = pd.read_csv("dataset.csv", header=0)

print("Rows loaded:", len(df))
print("Columns BEFORE fix:", df.columns.tolist())
print(df.head(3))

# ======================
# HARD CSV FIX (CRITICAL)
# ======================
# Case 1: CSV loaded as single column like ['text,emotion']
if len(df.columns) == 1:
    df = df.iloc[:, 0].astype(str).str.split(",", n=1, expand=True)
    df.columns = ["text", "emotion"]

# Case 2: Extra spaces or bad names
df.columns = [c.strip().lower() for c in df.columns]

print("Columns AFTER fix:", df.columns.tolist())
print(df.head(3))

# ======================
# FINAL SAFETY CHECK
# ======================
if "text" not in df.columns or "emotion" not in df.columns:
    raise RuntimeError(
        "CSV FORMAT ERROR: columns 'text' and 'emotion' not found"
    )

if df.empty:
    raise RuntimeError("Dataset is EMPTY")

# ======================
# TEXT PREPROCESSING
# ======================
df["text"] = df["text"].astype(str)
df["emotion"] = df["emotion"].astype(str)

lemmatizer = WordNetLemmatizer()

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    words = text.split()
    words = [lemmatizer.lemmatize(w) for w in words]
    return " ".join(words)

df["text"] = df["text"].apply(clean_text)

# Remove empty rows
df = df[df["text"].str.strip() != ""]

print("Rows after cleaning:", len(df))

# ======================
# FEATURES & LABELS
# ======================
X = df["text"]
y = df["emotion"]

# ======================
# VECTORIZATION
# ======================
vectorizer = TfidfVectorizer(
    max_features=8000,
    ngram_range=(1, 2),
    token_pattern=r"(?u)\b\w+\b"
)

X_vec = vectorizer.fit_transform(X)
print("Vocabulary size:", len(vectorizer.vocabulary_))

# ======================
# TRAIN / TEST SPLIT
# ======================
X_train, X_test, y_train, y_test = train_test_split(
    X_vec, y, test_size=0.2, random_state=42
)

# ======================
# MODEL TRAINING
# ======================
model = LinearSVC()
model.fit(X_train, y_train)

# ======================
# EVALUATION
# ======================
pred = model.predict(X_test)
print("Model Accuracy:", accuracy_score(y_test, pred))

# ======================
# SAVE MODEL
# ======================
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("✅ MODEL TRAINED AND SAVED SUCCESSFULLY")
