"""OPNsense Monit (Service Monitor) API wrapper"""

from typing import Dict, Any
from .client import OPNsenseClient


class SettingsController:
    """Settings Controller - Monit configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'monit/settings'

    def get(self) -> Dict[str, Any]:
        """Get monit settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set monit settings"""
        return self.client.post(f'{self.base}/set', json=data)


class ServiceController:
    """Service Controller - Monit service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'monit/service'

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure monit"""
        return self.client.post(f'{self.base}/reconfigure')

    def restart(self) -> Dict[str, Any]:
        """Restart monit service"""
        return self.client.post(f'{self.base}/restart')

    def status(self) -> Dict[str, Any]:
        """Get monit service status"""
        return self.client.get(f'{self.base}/status')


class MonitAPI:
    """Main Monit API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Monit API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.settings = SettingsController(self.client)
        self.service = ServiceController(self.client)
