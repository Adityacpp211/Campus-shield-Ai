import re
from typing import Dict, List

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None


class PrivacyAnalyzer:
    """Analyze forms and detect unnecessary data collection."""

    def __init__(self):
        self.sensitive_patterns = self._initialize_patterns()

    def _initialize_patterns(self) -> Dict:
        return {
            "aadhaar": {
                "patterns": [r"\b\d{4}\s?\d{4}\s?\d{4}\b", r"aadhaar", r"uid"],
                "risk_level": "high",
                "description": "Aadhaar number (national ID)",
            },
            "pan": {
                "patterns": [r"[A-Z]{5}\d{4}[A-Z]", r"pan\s*(?:card|number)?"],
                "risk_level": "high",
                "description": "PAN card number",
            },
            "phone": {
                "patterns": [
                    r"\b(?:\+91|0)?[6-9]\d{9}\b",
                    r"(?:phone|mobile|contact)\s*(?:no|number)?",
                ],
                "risk_level": "medium",
                "description": "Phone number",
            },
            "email": {
                "patterns": [
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
                ],
                "risk_level": "medium",
                "description": "Email address",
            },
            "dob": {
                "patterns": [
                    r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b",
                    r"(?:date\s*of\s*birth|dob|birth\s*date)",
                ],
                "risk_level": "medium",
                "description": "Date of birth",
            },
            "address": {
                "patterns": [r"address", r"pincode", r"zip\s*code", r"postal"],
                "risk_level": "medium",
                "description": "Physical address",
            },
            "financial": {
                "patterns": [
                    r"(?:bank|account)\s*(?:no|number)",
                    r"ifsc",
                    r"credit\s*card",
                    r"debit\s*card",
                ],
                "risk_level": "critical",
                "description": "Banking/financial information",
            },
            "password": {
                "patterns": [r"password", r"pin", r"secret"],
                "risk_level": "critical",
                "description": "Password or PIN",
            },
        }

    def analyze_form(self, html_content: str, form_purpose: str = None) -> Dict:
        """
        Analyze HTML form for privacy risks.
        Returns detailed privacy assessment.
        """
        if not BeautifulSoup:
            return {
                "risk_score": 0,
                "total_fields": 0,
                "sensitive_fields": [],
                "is_secure": True,
                "has_privacy_policy": False,
                "recommendations": ["Install beautifulsoup4 for full analysis"],
                "form_purpose": form_purpose,
            }

        soup = BeautifulSoup(html_content, "html.parser")

        # Extract form fields
        form_fields = []
        for input_tag in soup.find_all(["input", "textarea", "select"]):
            field_data = {
                "name": input_tag.get("name", ""),
                "type": input_tag.get("type", "text"),
                "placeholder": input_tag.get("placeholder", ""),
                "label": self._get_field_label(soup, input_tag),
                "required": input_tag.has_attr("required"),
            }
            form_fields.append(field_data)

        # Identify sensitive fields
        sensitive_fields = []
        for field in form_fields:
            field_text = f"{field['name']} {field['label']} {field['placeholder']}".lower()

            for data_type, patterns in self.sensitive_patterns.items():
                for pattern in patterns["patterns"]:
                    if re.search(pattern, field_text, re.IGNORECASE):
                        sensitive_fields.append({
                            "field_name": field["label"] or field["name"],
                            "data_type": data_type,
                            "risk_level": patterns["risk_level"],
                            "description": patterns["description"],
                            "required": field["required"],
                            "risk_reason": self._explain_field_risk(
                                data_type, form_purpose
                            ),
                        })
                        break

        # Calculate overall risk score
        risk_score = self._calculate_privacy_risk(sensitive_fields, form_purpose)

        # Check HTTPS
        is_secure = self._check_https(html_content)

        # Analyze privacy policy
        has_privacy_policy = bool(
            soup.find(string=re.compile(r"privacy\s*policy", re.IGNORECASE))
        )

        return {
            "risk_score": risk_score,
            "total_fields": len(form_fields),
            "sensitive_fields": sensitive_fields,
            "is_secure": is_secure,
            "has_privacy_policy": has_privacy_policy,
            "recommendations": self._generate_recommendations(
                sensitive_fields, is_secure
            ),
            "form_purpose": form_purpose,
        }

    def analyze_text_for_pii(self, text: str) -> Dict:
        """Scan text for personally identifiable information."""
        detected_pii = []

        for data_type, patterns in self.sensitive_patterns.items():
            for pattern in patterns["patterns"]:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    detected_pii.append({
                        "type": data_type,
                        "value_preview": (
                            match.group()[:20] + "..."
                            if len(match.group()) > 20
                            else match.group()
                        ),
                        "risk_level": patterns["risk_level"],
                        "position": list(match.span()),
                    })

        return {
            "pii_detected": len(detected_pii) > 0,
            "pii_count": len(detected_pii),
            "pii_items": detected_pii,
            "warning": (
                "Your message contains sensitive personal information"
                if detected_pii
                else None
            ),
        }

    def _get_field_label(self, soup, input_tag) -> str:
        """Extract label text for form field."""
        field_id = input_tag.get("id")
        if field_id:
            label = soup.find("label", {"for": field_id})
            if label:
                return label.get_text(strip=True)
        return ""

    def _explain_field_risk(self, data_type: str, form_purpose: str) -> str:
        """Explain why a field might be risky."""
        explanations = {
            "aadhaar": "Aadhaar is a sensitive government ID that can be used for identity theft",
            "pan": "PAN card is linked to financial records and should be shared carefully",
            "phone": "Phone numbers can be used for spam, tracking, or unauthorized contact",
            "email": "Email addresses can be used for spam and phishing campaigns",
            "financial": "Banking details should NEVER be shared via forms unless absolutely necessary",
            "password": "Never enter your password in untrusted forms - this is likely a phishing attempt",
            "dob": "Date of birth combined with other info can be used for identity theft",
            "address": "Physical address reveals your location and can compromise security",
        }
        return explanations.get(
            data_type, "This information is sensitive and should be shared carefully"
        )

    def _calculate_privacy_risk(
        self, sensitive_fields: List, form_purpose: str
    ) -> int:
        """Calculate overall privacy risk score (0-100)."""
        if not sensitive_fields:
            return 10

        risk_weights = {
            "critical": 40,
            "high": 25,
            "medium": 15,
            "low": 5,
        }

        total_risk = 0
        for field in sensitive_fields:
            risk = risk_weights.get(field["risk_level"], 10)
            if field["required"]:
                risk *= 1.5  # Increase risk for required fields
            total_risk += risk

        # Normalize to 0-100
        return min(int(total_risk), 100)

    def _check_https(self, html_content: str) -> bool:
        """Check if form uses HTTPS."""
        if not BeautifulSoup:
            return True
        soup = BeautifulSoup(html_content, "html.parser")
        form = soup.find("form")
        if form:
            action = form.get("action", "")
            return action.startswith("https://") if action else True
        return True

    def _generate_recommendations(
        self, sensitive_fields: List, is_secure: bool
    ) -> List[str]:
        """Generate privacy recommendations."""
        recommendations = []

        if not is_secure:
            recommendations.append(
                "⚠️ This form doesn't use HTTPS - your data may not be encrypted"
            )

        critical_fields = [
            f for f in sensitive_fields if f["risk_level"] == "critical"
        ]
        if critical_fields:
            recommendations.append(
                "🚨 Never share banking details or passwords through forms"
            )

        if len(sensitive_fields) > 5:
            recommendations.append(
                "📋 This form requests a lot of personal information - make sure you trust this source"
            )

        recommendations.append(
            "✅ Only fill out required fields - leave optional ones blank"
        )
        recommendations.append(
            "🔍 Check the website's privacy policy to understand how your data will be used"
        )

        return recommendations
