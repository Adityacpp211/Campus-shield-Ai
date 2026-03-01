import re
import hashlib
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User, ScanHistory
from app.schemas.phishing import PhishingScanRequest, PhishingScanResponse
from app.ml.phishing_detector import PhishingDetector
from app.ml.explainer import ThreatExplainer
from app.core.config import settings

router = APIRouter()

# Initialize ML models (singleton pattern)
phishing_detector = PhishingDetector(settings.PHISHING_MODEL_PATH)
explainer = ThreatExplainer()


@router.post("/scan", response_model=PhishingScanResponse)
async def scan_message(
    request: PhishingScanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Scan a message (email, SMS, WhatsApp) for phishing threats.
    Returns risk score, severity, detailed explanation, and indicators.
    """
    try:
        # Extract URLs from text
        urls = re.findall(
            r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]"
            r"|(?:%[0-9a-fA-F][0-9a-fA-F]))+",
            request.message_text,
        )

        # Run phishing detection
        analysis = phishing_detector.analyze(
            text=request.message_text,
            urls=urls if urls else None,
        )

        # Generate human-readable explanation
        explanation = explainer.explain_phishing_threat(analysis)

        # Create content hash for deduplication
        content_hash = hashlib.sha256(
            request.message_text.encode()
        ).hexdigest()

        # Save scan history
        scan_record = ScanHistory(
            user_id=current_user.id,
            scan_type="phishing",
            content_hash=content_hash,
            risk_score=analysis["risk_score"],
            is_threat=analysis["is_phishing"],
            threat_indicators=analysis["indicators"],
            explanation=explanation,
            scanned_at=datetime.utcnow(),
        )
        db.add(scan_record)
        db.commit()
        db.refresh(scan_record)

        return PhishingScanResponse(
            scan_id=scan_record.id,
            is_phishing=analysis["is_phishing"],
            risk_score=analysis["risk_score"],
            confidence=analysis["confidence"],
            severity=explanation["severity"],
            summary=explanation["summary"],
            detailed_explanation=explanation["detailed_explanation"],
            recommendation=explanation["recommendation"],
            indicators=analysis["indicators"],
            url_analysis=analysis.get("url_analysis", []),
            timestamp=scan_record.scanned_at.isoformat(),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scan failed: {str(e)}",
        )


@router.get("/history")
async def get_scan_history(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user's scan history."""
    scans = (
        db.query(ScanHistory)
        .filter(
            ScanHistory.user_id == current_user.id,
            ScanHistory.scan_type == "phishing",
        )
        .order_by(ScanHistory.scanned_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    results = []
    for scan in scans:
        results.append({
            "scan_id": scan.id,
            "risk_score": scan.risk_score,
            "is_threat": scan.is_threat,
            "indicators": scan.threat_indicators or [],
            "scanned_at": scan.scanned_at.isoformat() if scan.scanned_at else None,
            "scan_type": scan.scan_type,
        })

    return results
