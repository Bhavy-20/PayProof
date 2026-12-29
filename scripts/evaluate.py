#!/usr/bin/env python3
"""Evaluate ML models and generate reports for PayProof."""

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ml.models import URLClassifier, MessageClassifier, generate_synthetic_training_data


def main():
    print("=" * 60)
    print("PayProof ML Model Evaluation")
    print("=" * 60)

    # Load models
    url_clf = URLClassifier()
    url_clf.load()

    msg_clf = MessageClassifier()
    msg_clf.load()

    # Generate test data
    url_texts, url_labels, message_texts, message_labels = generate_synthetic_training_data()

    # Evaluate URL classifier
    print("\n--- URL Classifier Evaluation ---")
    url_correct = 0
    url_total = len(url_texts)
    url_preds = []
    for url, label in zip(url_texts, url_labels):
        pred_label, confidence = url_clf.predict(url)
        pred = 1 if pred_label == "RED" else 0
        url_preds.append(pred)
        if pred == label:
            url_correct += 1

    url_accuracy = url_correct / url_total if url_total > 0 else 0
    print(f"URL Classifier Accuracy: {url_accuracy:.4f} ({url_correct}/{url_total})")

    # Evaluate message classifier
    print("\n--- Message Classifier Evaluation ---")
    msg_correct = 0
    msg_total = len(message_texts)
    msg_preds = []
    for text, label in zip(message_texts, message_labels):
        pred_label, confidence = msg_clf.predict(text)
        pred = 1 if pred_label == "RED" else 0
        msg_preds.append(pred)
        if pred == label:
            msg_correct += 1

    msg_accuracy = msg_correct / msg_total if msg_total > 0 else 0
    print(f"Message Classifier Accuracy: {msg_accuracy:.4f} ({msg_correct}/{msg_total})")

    # Save evaluation report
    os.makedirs("../reports", exist_ok=True)
    report = {
        "url_classifier": {
            "accuracy": url_accuracy,
            "correct": url_correct,
            "total": url_total,
        },
        "message_classifier": {
            "accuracy": msg_accuracy,
            "correct": msg_correct,
            "total": msg_total,
        },
        "evaluated_at": str(__import__('datetime').datetime.now()),
        "data_source": "documented_synthetic",
    }

    with open("../reports/evaluation_report.json", "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nEvaluation report saved to reports/evaluation_report.json")
    print("\nEvaluation complete!")


if __name__ == "__main__":
    main()
