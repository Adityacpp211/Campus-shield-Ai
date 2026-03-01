import re
import numpy as np
from typing import Dict, List, Optional
from urllib.parse import urlparse

try:
    import tldextract
except ImportError:
    tldextract = None

try:
    import onnxruntime as ort
except ImportError:
    ort = None


class PhishingDetector:
    """
    AI-powered phishing detection engine.
    Uses ONNX model if available, otherwise falls back to rule-based heuristic scoring.
    """

    def __init__(self, model_path: str = None):
        self.session = None
        self.model_available = False

        if model_path and ort:
            try:
                self.session = ort.InferenceSession(model_path)
                self.model_available = True
            except Exception:
                pass  # Fall back to rule-based scoring

        self.feature_extractors = self._initialize_extractors()

    def _initialize_extractors(self) -> Dict:
        return {
            "urgency_keywords": [
                "urgent", "immediate", "verify", "suspended", "expire",
                "confirm", "update", "secure", "act now", "limited time",
                "account locked", "unauthorized", "unusual activity",
            ],
            "suspicious_patterns": [
                r"\b(?:click|verify|update)\s+(?:here|now|immediately)",
                r"(?:re-?)?(?:confirm|verify)\s+(?:your\s+)?(?:account|identity)",
                r"\$\d+|\d+\s*(?:lakh|crore|USD|INR)",
                r"(?:dear|hi)\s+(?:user|customer|member)",
            ],
            "trusted_domains": [".edu", ".gov", ".ac.in", ".edu.in"],
        }

    def extract_url_features(self, url: str) -> Dict[str, float]:
        """Extract features from URL for risk assessment."""
        parsed = urlparse(url)

        # Use tldextract if available, otherwise basic parsing
        if tldextract:
            ext = tldextract.extract(url)
            domain = ext.domain
            subdomain = ext.subdomain
            suffix = ext.suffix
        else:
            domain = parsed.netloc.split(".")[-2] if "." in parsed.netloc else parsed.netloc
            subdomain = ""
            suffix = parsed.netloc.split(".")[-1] if "." in parsed.netloc else ""

        features = {
            "url_length": float(len(url)),
            "has_ip": 1.0 if re.match(r"\d+\.\d+\.\d+\.\d+", parsed.netloc) else 0.0,
            "has_https": 1.0 if parsed.scheme == "https" else 0.0,
            "num_dots": float(url.count(".")),
            "num_hyphens": float(url.count("-")),
            "num_underscores": float(url.count("_")),
            "num_slashes": float(url.count("/")),
            "num_at_symbols": float(url.count("@")),
            "has_port": 1.0 if ":" in parsed.netloc.split("@")[-1].split("]")[-1] else 0.0,
            "is_shortened": 1.0 if domain in ["bit", "goo", "tinyurl", "ow", "t"] else 0.0,
            "subdomain_count": float(len(subdomain.split(".")) if subdomain else 0),
            "has_suspicious_tld": 0.0 if suffix in ["com", "org", "edu", "gov", "net"] else 1.0,
        }
        return features

    def extract_text_features(self, text: str) -> Dict[str, float]:
        """Extract features from message text for risk assessment."""
        text_lower = text.lower()

        features = {
            "urgency_score": sum(
                1 for kw in self.feature_extractors["urgency_keywords"]
                if kw in text_lower
            ) / len(self.feature_extractors["urgency_keywords"]),
            "pattern_matches": float(sum(
                1 for pattern in self.feature_extractors["suspicious_patterns"]
                if re.search(pattern, text_lower, re.IGNORECASE)
            )),
            "has_link": 1.0 if re.search(r"https?://", text) else 0.0,
            "capitalization_ratio": sum(1 for c in text if c.isupper()) / max(len(text), 1),
            "exclamation_count": float(text.count("!")),
            "question_count": float(text.count("?")),
            "text_length": float(len(text)),
            "word_count": float(len(text.split())),
            "contains_financial": 1.0 if re.search(r"\$|₹|payment|bank|card", text_lower) else 0.0,
        }
        return features

    def analyze(self, text: str, urls: List[str] = None) -> Dict:
        """
        Main analysis function.
        Returns risk score, phishing verdict, confidence, indicators, and URL analysis.
        """
        # Extract text features
        text_features = self.extract_text_features(text)

        # Analyze URLs if provided
        url_risks = []
        if urls:
            for url in urls:
                url_features = self.extract_url_features(url)
                url_risks.append({
                    "url": url,
                    "features": url_features,
                    "risk": self._calculate_url_risk(url_features),
                })

        # Try ML model first, fall back to heuristic
        if self.model_available and self.session:
            try:
                feature_vector = self._combine_features(text_features, url_risks)
                input_name = self.session.get_inputs()[0].name
                prediction = self.session.run(None, {input_name: feature_vector})
                risk_score = int(prediction[0][0] * 100)
                confidence = float(prediction[1][0] if len(prediction) > 1 else 0.85)
            except Exception:
                risk_score, confidence = self._heuristic_score(text_features, url_risks)
        else:
            risk_score, confidence = self._heuristic_score(text_features, url_risks)

        # Identify specific indicators
        indicators = self._identify_indicators(text, text_features, url_risks)

        return {
            "risk_score": risk_score,
            "is_phishing": risk_score > 70,
            "confidence": confidence,
            "indicators": indicators,
            "url_analysis": url_risks,
            "text_features": text_features,
        }

    def _heuristic_score(self, text_features: Dict, url_risks: List) -> tuple:
        """Rule-based heuristic scoring when no ML model is available."""
        score = 0.0

        # Urgency contribution (max 30)
        score += text_features["urgency_score"] * 30

        # Pattern matches (max 25)
        score += min(text_features["pattern_matches"] * 8, 25)

        # Financial references (15)
        score += text_features["contains_financial"] * 15

        # High caps ratio (10)
        if text_features["capitalization_ratio"] > 0.3:
            score += 10

        # Excessive punctuation (10)
        if text_features["exclamation_count"] > 3:
            score += 10

        # URL risks (max 30)
        if url_risks:
            max_url_risk = max(u["risk"] for u in url_risks)
            score += max_url_risk * 30

        # Has link in text (5)
        score += text_features["has_link"] * 5

        risk_score = min(int(score), 100)
        confidence = min(0.6 + (score / 200), 0.95)

        return risk_score, confidence

    def _calculate_url_risk(self, features: Dict[str, float]) -> float:
        """Calculate risk score for URL."""
        risk = 0.0
        risk += features["has_ip"] * 0.3
        risk += (1 - features["has_https"]) * 0.2
        risk += features["is_shortened"] * 0.25
        risk += min(features["num_hyphens"] / 5, 0.15)
        risk += features["has_suspicious_tld"] * 0.1
        return min(risk, 1.0)

    def _combine_features(self, text_features: Dict, url_risks: List) -> np.ndarray:
        """Combine all features into single vector for ML model."""
        features = list(text_features.values())

        # Add aggregated URL features
        if url_risks:
            avg_url_risk = sum(u["risk"] for u in url_risks) / len(url_risks)
            max_url_risk = max(u["risk"] for u in url_risks)
            features.extend([avg_url_risk, max_url_risk, float(len(url_risks))])
        else:
            features.extend([0.0, 0.0, 0.0])

        return np.array([features], dtype=np.float32)

    def _identify_indicators(
        self, text: str, text_features: Dict, url_risks: List
    ) -> List[str]:
        """Identify specific threat indicators for explainability."""
        indicators = []

        if text_features["urgency_score"] > 0.15:
            indicators.append("Uses urgent language to create pressure")

        if text_features["contains_financial"]:
            indicators.append("Contains financial or payment references")

        if text_features["pattern_matches"] > 0:
            indicators.append("Matches known phishing patterns")

        for url_risk in url_risks:
            if url_risk["risk"] > 0.5:
                indicators.append(f"Suspicious URL detected: {url_risk['url']}")
            if url_risk["features"]["is_shortened"]:
                indicators.append("Contains shortened URL that hides destination")
            if url_risk["features"]["has_ip"]:
                indicators.append("URL uses IP address instead of domain name")

        if re.search(r"(?:dear|hi)\s+(?:user|customer)", text.lower()):
            indicators.append("Generic greeting instead of personalized")

        if text_features["capitalization_ratio"] > 0.3:
            indicators.append("Excessive use of capital letters")

        if text_features["exclamation_count"] > 3:
            indicators.append("Excessive use of exclamation marks")

        return indicators
