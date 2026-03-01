import pytest
from app.ml.phishing_detector import PhishingDetector


@pytest.fixture
def detector():
    """Create a PhishingDetector with rule-based fallback (no ONNX model)."""
    return PhishingDetector(model_path=None)


def test_phishing_detection_high_risk(detector):
    """Test detection of obvious phishing attempt."""
    text = """
    URGENT: Your account has been suspended!
    Click here immediately to verify your identity: http://bit.ly/sus123
    Failure to act within 24 hours will result in permanent account closure.
    """

    result = detector.analyze(text, urls=["http://bit.ly/sus123"])

    assert result["risk_score"] > 40
    assert result["is_phishing"] or result["risk_score"] > 40
    assert len(result["indicators"]) > 0


def test_legitimate_message_low_risk(detector):
    """Test detection of legitimate message."""
    text = """
    Hi John,

    Thanks for your email. I've reviewed the document and everything looks good.
    Let me know if you need any clarification.

    Best regards,
    Sarah
    """

    result = detector.analyze(text)

    assert result["risk_score"] < 40
    assert result["is_phishing"] is False


def test_url_feature_extraction(detector):
    """Test URL feature extraction."""
    url = "http://192.168.1.1/login.php"
    features = detector.extract_url_features(url)

    assert features["has_ip"] == 1.0
    assert features["has_https"] == 0.0


def test_text_feature_extraction(detector):
    """Test text feature extraction."""
    text = "URGENT!!! Verify your account NOW!!!"
    features = detector.extract_text_features(text)

    assert features["urgency_score"] > 0
    assert features["exclamation_count"] >= 3


def test_financial_detection(detector):
    """Test detection of financial references."""
    text = "Your bank account payment of $500 is pending. Click to confirm."
    features = detector.extract_text_features(text)

    assert features["contains_financial"] == 1.0


def test_url_risk_calculation(detector):
    """Test URL risk scoring."""
    # IP-based URL should be high risk
    ip_features = detector.extract_url_features("http://192.168.1.1/login")
    ip_risk = detector._calculate_url_risk(ip_features)
    assert ip_risk > 0.3

    # HTTPS legitimate URL should be lower risk
    safe_features = detector.extract_url_features("https://google.com")
    safe_risk = detector._calculate_url_risk(safe_features)
    assert safe_risk < ip_risk


def test_indicators_generated(detector):
    """Test that appropriate indicators are generated."""
    text = "Dear Customer, URGENT! Click here to verify your bank account: http://evil.xyz/login"
    result = detector.analyze(text, urls=["http://evil.xyz/login"])

    assert len(result["indicators"]) > 0
    indicator_text = " ".join(result["indicators"]).lower()
    assert "urgent" in indicator_text or "phishing" in indicator_text or "financial" in indicator_text
