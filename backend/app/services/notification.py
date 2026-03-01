"""Notification service for security alerts."""
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class NotificationService:
    """Handle security notifications and alerts for users."""

    def __init__(self):
        self.notification_queue = []

    async def send_alert(
        self,
        user_id: int,
        alert_type: str,
        severity: str,
        title: str,
        description: str,
        metadata: Optional[Dict] = None,
    ) -> Dict:
        """Send a security alert notification to a user."""
        notification = {
            "user_id": user_id,
            "alert_type": alert_type,
            "severity": severity,
            "title": title,
            "description": description,
            "metadata": metadata or {},
        }

        self.notification_queue.append(notification)
        logger.info(
            f"Alert sent to user {user_id}: [{severity}] {title}"
        )

        return notification

    async def send_phishing_alert(
        self, user_id: int, risk_score: int, scan_id: int
    ) -> Dict:
        """Send a phishing detection alert."""
        severity = "critical" if risk_score >= 80 else "high" if risk_score >= 60 else "medium"
        return await self.send_alert(
            user_id=user_id,
            alert_type="phishing_detected",
            severity=severity,
            title="Phishing Attempt Detected",
            description=f"A message with risk score {risk_score}/100 was detected.",
            metadata={"scan_id": scan_id, "risk_score": risk_score},
        )


notification_service = NotificationService()
