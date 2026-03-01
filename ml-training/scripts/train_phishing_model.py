"""
Phishing Model Training Script
Trains a Random Forest classifier on phishing email data,
evaluates performance, and exports to ONNX format.
"""
import os
import re
import pickle

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

try:
    import onnx
    from skl2onnx import convert_sklearn
    from skl2onnx.common.data_types import FloatTensorType
    ONNX_AVAILABLE = True
except ImportError:
    ONNX_AVAILABLE = False
    print("Warning: ONNX libraries not installed. Model will be saved as pickle only.")


# ── Feature Extraction ─────────────────────────────────────────────

def extract_features(texts):
    """Extract hand-crafted features from email texts."""
    features = []

    for text in texts:
        text_lower = text.lower() if isinstance(text, str) else ""
        feature_dict = {
            "length": len(text_lower),
            "num_links": len(re.findall(r"http[s]?://", text_lower)),
            "urgency_words": sum(
                1
                for word in [
                    "urgent", "immediate", "verify", "suspended",
                    "expire", "confirm", "act now", "limited time",
                ]
                if word in text_lower
            ),
            "caps_ratio": (
                sum(1 for c in text if c.isupper()) / max(len(text), 1)
                if isinstance(text, str) else 0
            ),
            "exclamation_marks": text.count("!") if isinstance(text, str) else 0,
            "question_marks": text.count("?") if isinstance(text, str) else 0,
            "has_financial": int(
                bool(re.search(r"\$|payment|bank|account", text_lower))
            ),
            "generic_greeting": int(
                bool(re.search(r"dear (user|customer|member)", text_lower))
            ),
        }
        features.append(list(feature_dict.values()))

    return np.array(features, dtype=np.float32)


# ── Training ────────────────────────────────────────────────────────

def train_model(X_train, y_train):
    """Train Random Forest classifier."""
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=20,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    return model


# ── Evaluation ──────────────────────────────────────────────────────

def evaluate_model(model, X_test, y_test):
    """Evaluate model performance."""
    predictions = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, predictions))
    print("\nClassification Report:")
    print(classification_report(y_test, predictions))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    return predictions


# ── ONNX Conversion ─────────────────────────────────────────────────

def convert_to_onnx(model, X_sample, output_path):
    """Convert sklearn model to ONNX format."""
    if not ONNX_AVAILABLE:
        print("Skipping ONNX conversion (libraries not installed)")
        return

    initial_type = [("float_input", FloatTensorType([None, X_sample.shape[1]]))]
    onnx_model = convert_sklearn(model, initial_types=initial_type)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(onnx_model.SerializeToString())

    print(f"ONNX model saved to {output_path}")


# ── Synthetic Data Generator ─────────────────────────────────────────

def generate_synthetic_data(n_samples=1000):
    """Generate synthetic phishing dataset for demonstration."""
    np.random.seed(42)

    phishing_templates = [
        "URGENT: Your {service} account has been suspended! Click here to verify: {url}",
        "Dear Customer, We detected unusual activity on your account. Verify now: {url}",
        "Your {service} password expires today! Update immediately: {url}",
        "Congratulations! You won ${amount}! Claim your prize: {url}",
        "ALERT: Unauthorized login attempt. Secure your account: {url}",
        "Dear User, Your {service} account will be closed. Confirm identity: {url}",
        "ACT NOW! Limited time offer - click here: {url}",
        "Your payment of ${amount} failed. Update billing info: {url}",
    ]

    legit_templates = [
        "Hi {name}, thanks for your email. I've reviewed the document.",
        "Meeting reminder: Team standup at 10am tomorrow.",
        "Here are the notes from today's class on {topic}.",
        "The assignment deadline has been extended to next Friday.",
        "Welcome to {course}! Please check the syllabus attached.",
        "Your library book is due on {date}. Please return it on time.",
        "Campus event: {event} this Saturday at the main auditorium.",
        "Your grade for {course} has been posted. Check the portal.",
    ]

    services = ["Gmail", "Bank", "PayPal", "Amazon", "Netflix"]
    names = ["John", "Sarah", "Alex", "Priya", "Rahul"]
    topics = ["Data Structures", "Machine Learning", "Physics", "Literature"]
    courses = ["CS101", "MATH200", "ENG101", "BIO150"]
    events = ["Tech Fest", "Cultural Night", "Career Fair", "Hackathon"]

    data = []
    for _ in range(n_samples // 2):
        template = np.random.choice(phishing_templates)
        text = template.format(
            service=np.random.choice(services),
            url=f"http://{''.join(np.random.choice(list('abcdefghijklmnop'), 8))}.xyz/verify",
            amount=np.random.randint(100, 10000),
        )
        data.append({"text": text, "label": 1})

    for _ in range(n_samples // 2):
        template = np.random.choice(legit_templates)
        text = template.format(
            name=np.random.choice(names),
            topic=np.random.choice(topics),
            course=np.random.choice(courses),
            event=np.random.choice(events),
            date="March 15",
        )
        data.append({"text": text, "label": 0})

    return pd.DataFrame(data)


# ── Main ─────────────────────────────────────────────────────────────

def main():
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "phishing_emails.csv")
    model_dir = os.path.join(
        os.path.dirname(__file__), "..", "..", "backend", "models"
    )
    os.makedirs(model_dir, exist_ok=True)

    # Load or generate data
    if os.path.exists(data_path):
        print("Loading dataset...")
        df = pd.read_csv(data_path)
    else:
        print("No dataset found. Generating synthetic data...")
        df = generate_synthetic_data(2000)
        os.makedirs(os.path.dirname(data_path), exist_ok=True)
        df.to_csv(data_path, index=False)
        print(f"Synthetic dataset saved to {data_path}")

    # Extract features
    print("Extracting features...")
    X = extract_features(df["text"].values)
    y = df["label"].values

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y,
    )

    # Train model
    print("Training model...")
    model = train_model(X_train, y_train)

    # Evaluate
    print("\nEvaluating model...")
    evaluate_model(model, X_test, y_test)

    # Save as pickle
    pickle_path = os.path.join(model_dir, "phishing_classifier.pkl")
    with open(pickle_path, "wb") as f:
        pickle.dump(model, f)
    print(f"\nPickle model saved to {pickle_path}")

    # Convert to ONNX
    onnx_path = os.path.join(model_dir, "phishing_classifier.onnx")
    convert_to_onnx(model, X_train, onnx_path)

    print("\n✅ Training complete!")


if __name__ == "__main__":
    main()
