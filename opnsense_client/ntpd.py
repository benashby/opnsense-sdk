"""OPNsense NTPD (Network Time Protocol) API wrapper"""

from typing import Dict, Any
from .client import OPNsenseClient


class ServiceController:
    """Service Controller - NTP service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ntpd/service'

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure NTP service"""
        return self.client.post(f'{self.base}/reconfigure')

    def restart(self) -> Dict[str, Any]:
        """Restart NTP service"""
        return self.client.post(f'{self.base}/restart')

    def status(self) -> Dict[str, Any]:
        """Get NTP service status"""
        return self.client.get(f'{self.base}/status')


class NTPDAPI:
    """Main NTPD API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize NTPD API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.service = ServiceController(self.client)
