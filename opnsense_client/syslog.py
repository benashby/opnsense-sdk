"""OPNsense Syslog API wrapper"""

from typing import Dict, Any
from .client import OPNsenseClient


class SettingsController:
    """Settings Controller - Syslog configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'syslog/settings'

    def get(self) -> Dict[str, Any]:
        """Get syslog settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set syslog settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure syslog"""
        return self.client.post(f'{self.base}/reconfigure')


class SyslogAPI:
    """Main Syslog API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Syslog API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.settings = SettingsController(self.client)
