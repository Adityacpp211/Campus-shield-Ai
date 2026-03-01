from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class PhishingScanRequest(BaseModel):
    message_text: str
    source_type: Optional[str] = "unknown"  # email, sms, whatsapp, unknown


class URLAnalysis(BaseModel):
    url: str
    risk: float
    features: Dict[str, float]


class PhishingScanResponse(BaseModel):
    scan_id: int
    is_phishing: bool
    risk_score: int
    confidence: float
    severity: str
    summary: str
    detailed_explanation: str
    recommendation: str
    indicators: List[str]
    url_analysis: List[Dict[str, Any]] = []
    timestamp: str
