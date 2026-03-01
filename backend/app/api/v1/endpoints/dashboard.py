from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User, ScanHistory, Alert
from app.ml.explainer import ThreatExplainer
from app.services.analytics import analytics_service

router = APIRouter()
explainer = ThreatExplainer()


@router.get("/stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard statistics for the current user."""
    scans = (
        db.query(ScanHistory)
        .filter(ScanHistory.user_id == current_user.id)
        .all()
    )
    alerts = (
        db.query(Alert)
        .filter(Alert.user_id == current_user.id)
        .all()
    )

    stats = analytics_service.get_user_stats(scans, alerts)
    return stats


@router.get("/daily-tip")
async def get_daily_tip(
    current_user: User = Depends(get_current_user),
):
    """Get a personalized daily security tip."""
    user_profile = {
        "is_first_year": current_user.is_first_year,
        "institution": current_user.institution,
    }
    tip = explainer.generate_daily_tip(user_profile)
    return tip


@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get recent scan activity."""
    scans = (
        db.query(ScanHistory)
        .filter(ScanHistory.user_id == current_user.id)
        .order_by(ScanHistory.scanned_at.desc())
        .limit(limit)
        .all()
    )

    activity = []
    for scan in scans:
        activity.append({
            "id": scan.id,
            "scan_type": scan.scan_type,
            "risk_score": scan.risk_score,
            "is_threat": scan.is_threat,
            "scanned_at": scan.scanned_at.isoformat() if scan.scanned_at else None,
        })

    return activity
