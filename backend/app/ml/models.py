"""ML Models — XGBoost URL classifier + TF-IDF + Logistic Regression message classifier."""

import json
import math
import os
import pickle
from datetime import datetime, timezone
from typing import List, Tuple, Dict, Any, Optional

import numpy as np

# Optional imports with fallbacks
try:
    from sklearn.model_selection import train_test_split
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (
        precision_score, recall_score, f1_score,
        roc_auc_score, average_precision_score, confusion_matrix,
    )
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

from app.ml.link_scanner import scan_link, LinkScanResult
from app.config import settings


class URLClassifier:
    """XGBoost-based URL classifier trained on phishing/legitimate datasets."""

    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or os.path.join(
            os.path.dirname(__file__), "url_classifier.pkl"
        )
        self.model = None
        self.feature_names = [
            "has_https", "has_ip_host", "has_suspicious_tld",
            "has_brand_lookalike", "has_at_trick", "is_shortener",
            "has_apk", "has_upi_deep_link", "has_punycode",
            "is_long_url", "url_length", "num_digits",
            "num_special_chars", "num_subdomains",
        ]

    def _extract_features(self, url: str) -> np.ndarray:
        """Extract numeric features from a URL."""
        from app.ml.link_scanner import (
            is_non_https, is_ip_host, has_suspicious_tld,
            has_brand_lookalike, has_at_trick, is_shortener,
            has_apk_download, has_upi_deep_link, has_punycode_or_idn,
            is_long_or_high_entropy,
        )

        features = []
        features.append(0 if is_non_https(url) else 1)  # has_https
        features.append(1 if is_ip_host(urllib_parse_url(url)) else 0)
        features.append(1 if has_suspicious_tld(url) else 0)
        features.append(1 if has_brand_lookalike(url) else 0)
        features.append(1 if has_at_trick(url) else 0)
        features.append(1 if is_shortener(url) else 0)
        features.append(1 if has_apk_download(url) else 0)
        features.append(1 if has_upi_deep_link(url) else 0)
        features.append(1 if has_punycode_or_idn(url) else 0)
        features.append(1 if is_long_or_high_entropy(url) else 0)
        features.append(len(url))
        features.append(sum(c.isdigit() for c in url))
        features.append(sum(not c.isalnum() for c in url))
        features.append(url.count('.') - 1)  # subdomains approx

        return np.array(features, dtype=np.float32).reshape(1, -1)

    def predict(self, url: str) -> Tuple[str, float]:
        """Predict if a URL is phishing (RED) or legitimate (GREEN).

        Returns (label, confidence).
        """
        if not XGBOOST_AVAILABLE or self.model is None:
            # Fallback to heuristic scanner
            result = scan_link(url)
            return result.risk_level, result.risk_score

        features = self._extract_features(url)
        prob = self.model.predict_proba(features)[0][1]
        label = "RED" if prob > 0.5 else "GREEN"
        return label, float(prob)

    def train(self, urls: List[str], labels: List[int],
              test_size: float = 0.2, random_state: int = 42) -> Dict[str, float]:
        """Train the XGBoost classifier.

        Args:
            urls: List of URLs
            labels: List of labels (1=phishing, 0=legitimate)
            test_size: Fraction for test split
            random_state: Random seed

        Returns:
            Dict with precision, recall, F1, ROC-AUC, PR-AUC
        """
        if not XGBOOST_AVAILABLE or not SKLEARN_AVAILABLE:
            raise ImportError("xgboost and scikit-learn required for training")

        X = np.vstack([self._extract_features(u).flatten() for u in urls])
        y = np.array(labels)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=random_state,
        )
        self.model.fit(X_train, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1]

        metrics = {
            "precision": float(precision_score(y_test, y_pred)),
            "recall": float(recall_score(y_test, y_pred)),
            "f1": float(f1_score(y_test, y_pred)),
            "roc_auc": float(roc_auc_score(y_test, y_prob)),
            "pr_auc": float(average_precision_score(y_test, y_prob)),
        }

        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        metrics["confusion_matrix"] = cm.tolist()

        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, "wb") as f:
            pickle.dump(self.model, f)

        return metrics

    def save(self):
        """Save the trained model."""
        if self.model is not None:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, "wb") as f:
                pickle.dump(self.model, f)

    def load(self):
        """Load a trained model."""
        if os.path.exists(self.model_path):
            with open(self.model_path, "rb") as f:
                self.model = pickle.load(f)


def urllib_parse_url(url: str):
    """Helper to parse URL for host extraction."""
    from urllib.parse import urlparse
    return urlparse(url)


class MessageClassifier:
    """TF-IDF + Logistic Regression scam-message classifier."""

    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or os.path.join(
            os.path.dirname(__file__), "message_classifier.pkl"
        )
        self.vectorizer_path = model_path.replace(".pkl", "_vectorizer.pkl") if model_path else os.path.join(
            os.path.dirname(__file__), "message_classifier_vectorizer.pkl"
        )
        self.vectorizer = None
        self.model = None

    def predict(self, text: str) -> Tuple[str, float]:
        """Predict if a message is a scam.

        Returns (label, confidence).
        """
        if not SKLEARN_AVAILABLE or self.model is None or self.vectorizer is None:
            # Fallback to heuristic scanner
            from app.ml.link_scanner import scan_message
            result = scan_message(text)
            return result.risk_level, result.risk_score

        X = self.vectorizer.transform([text])
        prob = self.model.predict_proba(X)[0][1]
        label = "RED" if prob > 0.5 else "GREEN"
        return label, float(prob)

    def train(self, texts: List[str], labels: List[int],
              test_size: float = 0.2, random_state: int = 42) -> Dict[str, float]:
        """Train the TF-IDF + Logistic Regression classifier.

        Returns:
            Dict with precision, recall, F1, ROC-AUC, PR-AUC
        """
        if not SKLEARN_AVAILABLE:
            raise ImportError("scikit-learn required for training")

        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words='english',
        )
        X = self.vectorizer.fit_transform(texts)
        y = np.array(labels)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        self.model = LogisticRegression(
            max_iter=1000,
            random_state=random_state,
        )
        self.model.fit(X_train, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1]

        metrics = {
            "precision": float(precision_score(y_test, y_pred)),
            "recall": float(recall_score(y_test, y_pred)),
            "f1": float(f1_score(y_test, y_pred)),
            "roc_auc": float(roc_auc_score(y_test, y_prob)),
            "pr_auc": float(average_precision_score(y_test, y_prob)),
        }

        cm = confusion_matrix(y_test, y_pred)
        metrics["confusion_matrix"] = cm.tolist()

        # Save model and vectorizer
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, "wb") as f:
            pickle.dump(self.model, f)
        with open(self.vectorizer_path, "wb") as f:
            pickle.dump(self.vectorizer, f)

        return metrics

    def save(self):
        """Save the trained model and vectorizer."""
        if self.model is not None:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, "wb") as f:
                pickle.dump(self.model, f)
        if self.vectorizer is not None and self.vectorizer_path:
            with open(self.vectorizer_path, "wb") as f:
                pickle.dump(self.vectorizer, f)

    def load(self):
        """Load trained model and vectorizer."""
        if os.path.exists(self.model_path):
            with open(self.model_path, "rb") as f:
                self.model = pickle.load(f)
        if self.vectorizer_path and os.path.exists(self.vectorizer_path):
            with open(self.vectorizer_path, "rb") as f:
                self.vectorizer = pickle.load(f)


def generate_synthetic_training_data() -> Tuple[List[str], List[int], List[str], List[int]]:
    """Generate documented synthetic training data for ML models.

    Returns:
        (url_texts, url_labels, message_texts, message_labels)
        Labels: 1=scam/phishing, 0=legitimate
    """
    # URL training data (synthetic, documented)
    url_texts = [
        # Phishing URLs (1)
        "http://secure-paytm-verify.tk/kyc-update",
        "http://192.168.1.1/bank-login",
        "http://paytm-cashback-claim.ml/refund",
        "https://bit.ly/3xyzabc",
        "http://npcidverification.cf/verify",
        "http://xn--paysafe-9ta.com/login",
        "http://airtel-reward-win.top/claim",
        "https://fake-bank.com.apk/download",
        "http://upi-payment-verify.ga/upi",
        "http://incometax-refund-claim.gq/refund",
        "http://courier-delivery-fee.xyz/pay",
        "http://job-registration-fee.ml/apply",
        # Legitimate URLs (0)
        "https://www.paytm.com",
        "https://www.phonepe.com",
        "https://pay.google.com",
        "https://www.amazon.in",
        "https://www.flipkart.com",
        "https://www.npci.org.in",
        "https://bankofbaroda.in",
        "https://www.hdfcbank.com",
        "https://www.icicibank.com",
        "https://www.axisbank.co.in",
        "https://www.uidai.gov.in",
        "https://www.incometax.gov.in",
    ]
    url_labels = [1] * 12 + [0] * 12

    # Message training data (synthetic, documented)
    message_texts = [
        # Scam messages (1)
        "Your KYC is expired. Update now at http://secure-kyc.tk/update",
        "You won a lottery of Rs 50000! Claim at http://lottery-win.ml",
        "Your account will be blocked. Pay Rs 100 to unblock at http://block.ml",
        "Refund of Rs 2000 pending. Pay processing fee at http://refund.cf",
        "Courier delivery fee Rs 50. Pay at http://courier.xyz",
        "Job offer! Pay registration fee at http://job.ml",
        "Your UPI PIN has expired. Enter new PIN at http://pin.tk",
        "Congratulations! You won iPhone. Click http://prize.gq",
        "Account suspicious activity. Verify at http://verify.cf",
        "Cashback Rs 5000. Claim now at http://cashback.ml",
        # Legitimate messages (0)
        "Your payment of Rs 500 has been credited to your account.",
        "Thank you for using Paytm. Transaction successful.",
        "Your bank statement for December is available.",
        "OTP for login is 123456. Do not share with anyone.",
        "Your monthly SIP of Rs 1000 has been deducted.",
        "Bill payment of Rs 499 completed successfully.",
        "Your account balance is Rs 15000.00.",
        "Transaction of Rs 200 to Merchant Store completed.",
        "Welcome to HDFC Bank mobile banking.",
        "Your credit card bill of Rs 3000 is due on 25th.",
    ]
    message_labels = [1] * 10 + [0] * 10

    return url_texts, url_labels, message_texts, message_labels
