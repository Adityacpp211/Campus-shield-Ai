"""Analytics service for scan statistics and insights."""
from typing import Dict, List, Optional
from datetime import datetime, timedelta


class AnalyticsService:
    """Generate analytics and statistics for user dashboard."""

    def get_user_stats(self, scans: list, alerts: list) -> Dict:
        """Generate user-specific statistics."""
        total_scans = len(scans)
        threats_detected = sum(1 for s in scans if s.is_threat)
        safe_messages = total_scans - threats_detected

        # Calculate average risk score
        avg_risk = (
            sum(s.risk_score for s in scans) / total_scans
            if total_scans > 0
            else 0
        )

        # Recent activity (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_scans = [
            s for s in scans
            if s.scanned_at and s.scanned_at >= week_ago
        ]

        return {
            "total_scans": total_scans,
            "threats_detected": threats_detected,
            "safe_messages": safe_messages,
            "average_risk_score": round(avg_risk, 1),
            "recent_scans_count": len(recent_scans),
            "unread_alerts": sum(1 for a in alerts if not a.is_read),
            "protection_score": self._calculate_protection_score(
                total_scans, threats_detected
            ),
        }

    def _calculate_protection_score(
        self, total_scans: int, threats_detected: int
    ) -> int:
        """Calculate user's protection score based on usage."""
        if total_scans == 0:
            return 50  # Baseline

        # More scans = better protection awareness
        usage_score = min(total_scans * 5, 40)

        # Successfully detecting threats is good
        detection_score = min(threats_detected * 10, 30)

        # Base score
        base = 30

        return min(base + usage_score + detection_score, 100)


analytics_service = AnalyticsService()
