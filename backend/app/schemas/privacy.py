from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class PrivacyAnalysisRequest(BaseModel):
    html_content: str
    form_purpose: Optional[str] = None


class SensitiveField(BaseModel):
    field_name: str
    data_type: str
    risk_level: str
    description: str
    required: bool
    risk_reason: str


class PrivacyAnalysisResponse(BaseModel):
    risk_score: int
    severity: str
    total_fields: int
    sensitive_fields: List[Dict[str, Any]]
    is_secure: bool
    has_privacy_policy: bool
    summary: str
    detailed_explanation: str
    recommendation: str
    recommendations: List[str]


class PIICheckResponse(BaseModel):
    pii_detected: bool
    pii_count: int
    pii_items: List[Dict[str, Any]]
    warning: Optional[str] = None
