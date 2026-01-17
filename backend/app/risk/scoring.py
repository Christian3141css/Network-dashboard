"""
Risk scoring engine for network devices.
Logic-based scoring - no AI/ML.
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta


class RiskScorer:
    """Calculate risk scores for network devices."""

    def __init__(
        self,
        risky_ports: List[int],
        iot_patterns: List[str],
        new_device_threshold_hours: int = 1
    ):
        """
        Initialize risk scorer.

        Args:
            risky_ports: List of port numbers considered risky
            iot_patterns: Keyword patterns for IoT device detection
            new_device_threshold_hours: Hours to consider a device "new"
        """
        self.risky_ports = set(risky_ports)
        self.iot_patterns = [p.lower() for p in iot_patterns]
        self.new_device_threshold = timedelta(hours=new_device_threshold_hours)

    def calculate_risk(
        self,
        open_ports: List[int],
        vendor: Optional[str],
        hostname: Optional[str],
        first_seen: str,
        device_type: Optional[str] = None
    ) -> Tuple[int, str, str]:
        """
        Calculate risk score for a device.

        Args:
            open_ports: List of open port numbers
            vendor: Device vendor/manufacturer
            hostname: Device hostname
            first_seen: ISO timestamp of first discovery
            device_type: Device type classification

        Returns:
            Tuple of (risk_score, risk_level, explanation)
        """
        score = 0
        reasons = []

        # Base score
        score += 20
        reasons.append("Base risk score")

        # Check for risky open ports
        risky_open = [port for port in open_ports if port in self.risky_ports]
        if risky_open:
            port_score = len(risky_open) * 10
            score += port_score
            reasons.append(f"{len(risky_open)} risky port(s) open: {risky_open}")

        # Check for too many open ports (potential vulnerability)
        if len(open_ports) > 10:
            score += 15
            reasons.append(f"High number of open ports ({len(open_ports)})")

        # Check if device is IoT
        is_iot = self._is_iot_device(vendor, hostname, device_type)
        if is_iot:
            score += 20
            reasons.append("IoT device (typically less secure)")

        # Check if newly discovered
        try:
            first_seen_dt = datetime.fromisoformat(first_seen)
            age = datetime.now() - first_seen_dt

            if age < self.new_device_threshold:
                score += 30
                reasons.append("Newly discovered device (requires verification)")
        except Exception:
            pass

        # Check for specific risky combinations
        if 23 in open_ports:  # Telnet
            score += 15
            reasons.append("Telnet enabled (unencrypted)")

        if 21 in open_ports:  # FTP
            score += 10
            reasons.append("FTP enabled (unencrypted)")

        if 3389 in open_ports:  # RDP
            score += 10
            reasons.append("RDP exposed")

        # Cap score at 100
        score = min(score, 100)

        # Determine risk level
        if score >= 70:
            risk_level = "HIGH"
        elif score >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        explanation = " | ".join(reasons) if reasons else "No significant risks detected"

        return score, risk_level, explanation

    def _is_iot_device(
        self,
        vendor: Optional[str],
        hostname: Optional[str],
        device_type: Optional[str]
    ) -> bool:
        """
        Detect if device is likely an IoT device.

        Args:
            vendor: Device vendor
            hostname: Device hostname
            device_type: Device type

        Returns:
            True if device appears to be IoT
        """
        # Check vendor
        if vendor:
            vendor_lower = vendor.lower()
            for pattern in self.iot_patterns:
                if pattern in vendor_lower:
                    return True

        # Check hostname
        if hostname:
            hostname_lower = hostname.lower()
            for pattern in self.iot_patterns:
                if pattern in hostname_lower:
                    return True

        # Check device type
        if device_type:
            device_type_lower = device_type.lower()
            for pattern in self.iot_patterns:
                if pattern in device_type_lower:
                    return True

        return False

    def should_alert(self, risk_score: int, risk_level: str, is_new_device: bool) -> bool:
        """
        Determine if an alert should be triggered.

        Args:
            risk_score: Calculated risk score
            risk_level: Risk level string
            is_new_device: Whether device is newly discovered

        Returns:
            True if alert should be triggered
        """
        # Alert on high risk
        if risk_level == "HIGH":
            return True

        # Alert on new devices
        if is_new_device:
            return True

        return False


def calculate_device_risk(
    open_ports: List[int],
    vendor: Optional[str],
    hostname: Optional[str],
    first_seen: str,
    device_type: Optional[str],
    risky_ports: List[int],
    iot_patterns: List[str],
    new_device_threshold_hours: int = 1
) -> Dict[str, any]:
    """
    Calculate risk for a device.

    Returns:
        Dict with risk_score, risk_level, risk_explanation
    """
    scorer = RiskScorer(
        risky_ports=risky_ports,
        iot_patterns=iot_patterns,
        new_device_threshold_hours=new_device_threshold_hours
    )

    score, level, explanation = scorer.calculate_risk(
        open_ports=open_ports,
        vendor=vendor,
        hostname=hostname,
        first_seen=first_seen,
        device_type=device_type
    )

    return {
        "risk_score": score,
        "risk_level": level,
        "risk_explanation": explanation
    }
