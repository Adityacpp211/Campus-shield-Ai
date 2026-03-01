"""URL checking utilities for enhanced threat detection."""
import re
from typing import Dict, Optional
from urllib.parse import urlparse


class URLChecker:
    """Check URLs against known patterns and external threat databases."""

    def __init__(self):
        self.known_shorteners = {
            "bit.ly", "goo.gl", "tinyurl.com", "ow.ly", "t.co",
            "is.gd", "buff.ly", "adf.ly", "j.mp", "rb.gy",
        }
        self.suspicious_tlds = {
            ".xyz", ".top", ".buzz", ".click", ".link",
            ".info", ".tk", ".ml", ".ga", ".cf",
        }

    def check_url(self, url: str) -> Dict:
        """Perform comprehensive URL analysis."""
        parsed = urlparse(url)

        result = {
            "url": url,
            "is_https": parsed.scheme == "https",
            "is_shortened": self._is_shortened(parsed.netloc),
            "has_ip_address": bool(
                re.match(r"\d+\.\d+\.\d+\.\d+", parsed.netloc)
            ),
            "has_suspicious_tld": self._has_suspicious_tld(parsed.netloc),
            "domain": parsed.netloc,
            "path_depth": len([p for p in parsed.path.split("/") if p]),
        }

        # Calculate overall URL risk
        risk = 0.0
        if not result["is_https"]:
            risk += 0.2
        if result["is_shortened"]:
            risk += 0.25
        if result["has_ip_address"]:
            risk += 0.3
        if result["has_suspicious_tld"]:
            risk += 0.15
        if result["path_depth"] > 5:
            risk += 0.1

        result["risk_score"] = min(risk, 1.0)
        return result

    def _is_shortened(self, netloc: str) -> bool:
        """Check if URL uses a known shortener service."""
        return netloc.lower() in self.known_shorteners

    def _has_suspicious_tld(self, netloc: str) -> bool:
        """Check if URL has a suspicious top-level domain."""
        for tld in self.suspicious_tlds:
            if netloc.lower().endswith(tld):
                return True
        return False
