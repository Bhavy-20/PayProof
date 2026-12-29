#!/usr/bin/env python3
"""Train ML models for PayProof detection engine."""

import os
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from app.ml.models import URLClassifier, MessageClassifier, generate_synthetic_training_data
from app.config import settings


def main():
    print("=" * 60)
    print("PayProof ML Model Training")
    print("=" * 60)

    # Generate synthetic training data
    url_texts, url_labels, message_texts, message_labels = generate_synthetic_training_data()

    print(f"\nURL training data: {len(url_texts)} samples ({sum(url_labels)} phishing, {len(url_labels) - sum(url_labels)} legitimate)")
    print(f"Message training data: {len(message_texts)} samples ({sum(message_labels)} scam, {len(message_labels) - sum(message_labels)} legitimate)")

    # Train URL classifier
    print("\n--- Training URL Classifier (XGBoost) ---")
    url_clf = URLClassifier()
    url_metrics = url_clf.train(url_texts, url_labels)
    url_clf.save()

    print(f"URL Classifier Metrics:")
    for key, value in url_metrics.items():
        if key != "confusion_matrix":
            print(f"  {key}: {value:.4f}")
    print(f"  confusion_matrix: {url_metrics['confusion_matrix']}")

    # Train message classifier
    print("\n--- Training Message Classifier (TF-IDF + Logistic Regression) ---")
    msg_clf = MessageClassifier()
    msg_metrics = msg_clf.train(message_texts, message_labels)
    msg_clf.save()

    print(f"Message Classifier Metrics:")
    for key, value in msg_metrics.items():
        if key != "confusion_matrix":
            print(f"  {key}: {value:.4f}")
    print(f"  confusion_matrix: {msg_metrics['confusion_matrix']}")

    # Save metrics to reports/
    os.makedirs("../reports", exist_ok=True)
    report = {
        "url_classifier": url_metrics,
        "message_classifier": msg_metrics,
        "trained_at": str(__import__('datetime').datetime.now()),
        "data_source": "documented_synthetic",
        "model_version": "1.0.0",
    }

    with open("../reports/ml_metrics.json", "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nMetrics saved to reports/ml_metrics.json")
    print("\nTraining complete!")


if __name__ == "__main__":
    main()
