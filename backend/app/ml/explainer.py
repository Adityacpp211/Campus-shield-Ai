import re
import random
from typing import Dict, List


class ThreatExplainer:
    """Generate human-readable explanations for security threats."""

    def __init__(self):
        self.explanation_templates = self._load_templates()

    def _load_templates(self) -> Dict:
        return {
            "phishing": {
                "high_urgency": (
                    "This message uses urgent language like '{keywords}' "
                    "to pressure you into acting quickly without thinking."
                ),
                "suspicious_url": "The link '{url}' is suspicious because {reason}.",
                "generic_greeting": (
                    "The message uses a generic greeting instead of your name, "
                    "common in mass phishing campaigns."
                ),
                "financial_request": (
                    "This message requests financial information or payment, "
                    "which legitimate institutions rarely do via email/text."
                ),
                "spoofed_sender": (
                    "The sender address '{sender}' may be spoofed "
                    "to look like '{legitimate}'."
                ),
                "shortened_url": (
                    "The message contains a shortened URL that hides "
                    "the real destination."
                ),
                "new_domain": (
                    "The domain '{domain}' was registered recently "
                    "({days} days ago), common with phishing sites."
                ),
            },
            "privacy": {
                "unnecessary_data": (
                    "This form requests '{field}' which is not necessary "
                    "for {purpose}."
                ),
                "excessive_permissions": (
                    "The application requests access to {permissions}, "
                    "more than needed."
                ),
                "insecure_transmission": (
                    "This form doesn't use secure HTTPS encryption "
                    "for sensitive data."
                ),
                "third_party_sharing": (
                    "Your data may be shared with third parties: {parties}."
                ),
            },
        }

    def explain_phishing_threat(self, analysis: Dict) -> Dict:
        """Generate detailed explanation for phishing threat."""
        risk_score = analysis["risk_score"]
        indicators = analysis["indicators"]

        # Determine severity
        if risk_score >= 80:
            severity = "CRITICAL"
            recommendation = (
                "Do not interact with this message. Delete it immediately."
            )
            color = "red"
        elif risk_score >= 60:
            severity = "HIGH"
            recommendation = (
                "Be very cautious. Verify the sender through official "
                "channels before taking any action."
            )
            color = "orange"
        elif risk_score >= 40:
            severity = "MEDIUM"
            recommendation = (
                "Exercise caution. Double-check the sender and any links "
                "before proceeding."
            )
            color = "yellow"
        else:
            severity = "LOW"
            recommendation = (
                "This message appears safe, but always stay vigilant."
            )
            color = "green"

        # Build detailed explanation
        explanation_parts = []

        # Main threat summary
        if analysis["is_phishing"]:
            explanation_parts.append(
                "🚨 This message shows multiple signs of a phishing attempt - "
                "a cyber attack designed to steal your personal information, "
                "passwords, or money."
            )
        else:
            explanation_parts.append(
                "ℹ️ This message has been analyzed for potential threats."
            )

        # Explain specific indicators
        if indicators:
            explanation_parts.append("\n**Why this is suspicious:**\n")
            for idx, indicator in enumerate(indicators, 1):
                explanation_parts.append(f"{idx}. {indicator}")

        # URL-specific warnings
        if analysis.get("url_analysis"):
            explanation_parts.append("\n**Link Analysis:**")
            for url_data in analysis["url_analysis"]:
                if url_data["risk"] > 0.5:
                    explanation_parts.append(
                        f"- The link `{url_data['url']}` is risky "
                        f"(risk score: {url_data['risk']:.0%})"
                    )

        # Educational component
        explanation_parts.append(
            "\n**💡 What you should know:**\n"
            "- Legitimate organizations never ask for passwords via email/text\n"
            "- Always verify sender identity through official channels\n"
            "- Hover over links to see the real destination before clicking\n"
            "- When in doubt, contact the organization directly using "
            "official contact info"
        )

        return {
            "severity": severity,
            "severity_color": color,
            "risk_score": risk_score,
            "summary": explanation_parts[0] if explanation_parts else "",
            "detailed_explanation": "\n".join(explanation_parts),
            "recommendation": recommendation,
            "indicators": indicators,
            "learn_more_url": "https://campusshield.edu/learn/phishing",
            "timestamp": analysis.get("timestamp"),
        }

    def explain_privacy_risk(self, analysis: Dict) -> Dict:
        """Generate explanation for privacy risks in forms."""
        risk_score = analysis["risk_score"]
        sensitive_fields = analysis.get("sensitive_fields", [])

        if risk_score >= 70:
            severity = "HIGH"
            color = "red"
            recommendation = (
                "Reconsider sharing this information. "
                "Only provide if absolutely necessary."
            )
        elif risk_score >= 40:
            severity = "MEDIUM"
            color = "orange"
            recommendation = (
                "Be cautious. Only share if you trust this organization."
            )
        else:
            severity = "LOW"
            color = "green"
            recommendation = "This appears reasonable for the stated purpose."

        explanation_parts = []

        if sensitive_fields:
            explanation_parts.append(
                f"⚠️ This form requests {len(sensitive_fields)} sensitive "
                "data field(s) that could compromise your privacy if misused."
            )

            explanation_parts.append("\n**Sensitive information requested:**")
            for field in sensitive_fields:
                explanation_parts.append(
                    f"- **{field['field_name']}**: {field['risk_reason']}"
                )

            explanation_parts.append(
                "\n**🛡️ Privacy Tips:**\n"
                "- Only share information truly required for the service\n"
                "- Check if the website uses HTTPS (lock icon in browser)\n"
                "- Read the privacy policy to understand data usage\n"
                "- Consider if you really need this service/form"
            )
        else:
            explanation_parts.append("Form appears safe - no sensitive fields detected.")

        return {
            "severity": severity,
            "severity_color": color,
            "risk_score": risk_score,
            "summary": explanation_parts[0] if explanation_parts else "Form appears safe",
            "detailed_explanation": "\n".join(explanation_parts),
            "recommendation": recommendation,
            "sensitive_fields_count": len(sensitive_fields),
            "timestamp": analysis.get("timestamp"),
        }

    def generate_daily_tip(self, user_profile: Dict = None) -> Dict:
        """Generate personalized daily security tip."""
        tips_for_first_years = [
            {
                "title": "🔒 Use Strong, Unique Passwords",
                "content": (
                    "Create passwords with 12+ characters mixing letters, "
                    "numbers, and symbols. Use a different password for "
                    "each account."
                ),
                "action": "Set up a password manager like Bitwarden (free for students)",
            },
            {
                "title": "📧 Verify Before You Click",
                "content": (
                    "Before clicking any link in emails/messages, hover "
                    "over it to see the real destination. If it looks "
                    "suspicious, don't click!"
                ),
                "action": "Practice: Hover over links to check URLs",
            },
            {
                "title": "🌐 Beware of Public WiFi",
                "content": (
                    "Public WiFi networks aren't secure. Avoid accessing "
                    "banking, email, or entering passwords when connected "
                    "to public networks."
                ),
                "action": "Use mobile data for sensitive tasks or install a VPN",
            },
            {
                "title": "🎣 Spot Phishing Red Flags",
                "content": (
                    "Watch for: urgent language, generic greetings, "
                    "spelling errors, requests for personal info, and "
                    "suspicious sender addresses."
                ),
                "action": "Forward suspicious emails to your IT security team",
            },
            {
                "title": "🔐 Enable Two-Factor Authentication",
                "content": (
                    "2FA adds extra security beyond passwords. Even if "
                    "someone steals your password, they can't access your "
                    "account without the second factor."
                ),
                "action": "Enable 2FA on email, social media, and banking apps",
            },
        ]

        # Select tip based on user's profile or random
        tip = random.choice(tips_for_first_years)
        return tip
