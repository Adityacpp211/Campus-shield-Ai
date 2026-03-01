from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.privacy import (
    PrivacyAnalysisRequest,
    PrivacyAnalysisResponse,
    PIICheckResponse,
)
from app.ml.privacy_analyzer import PrivacyAnalyzer
from app.ml.explainer import ThreatExplainer

router = APIRouter()

privacy_analyzer = PrivacyAnalyzer()
explainer = ThreatExplainer()


@router.post("/analyze-form", response_model=PrivacyAnalysisResponse)
async def analyze_form(
    request: PrivacyAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyze a web form for privacy risks."""
    try:
        # Run privacy analysis
        analysis = privacy_analyzer.analyze_form(
            html_content=request.html_content,
            form_purpose=request.form_purpose,
        )

        # Generate explanation
        explanation = explainer.explain_privacy_risk(analysis)

        return PrivacyAnalysisResponse(
            risk_score=analysis["risk_score"],
            severity=explanation["severity"],
            total_fields=analysis["total_fields"],
            sensitive_fields=analysis["sensitive_fields"],
            is_secure=analysis["is_secure"],
            has_privacy_policy=analysis["has_privacy_policy"],
            summary=explanation["summary"],
            detailed_explanation=explanation["detailed_explanation"],
            recommendation=explanation["recommendation"],
            recommendations=analysis["recommendations"],
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )


@router.post("/check-text-pii", response_model=PIICheckResponse)
async def check_text_for_pii(
    text: str,
    current_user: User = Depends(get_current_user),
):
    """Check if text contains personally identifiable information."""
    result = privacy_analyzer.analyze_text_for_pii(text)
    return PIICheckResponse(**result)
