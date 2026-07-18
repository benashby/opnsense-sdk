"""OPNsense DNSMasq (DNS Forwarder) API wrapper"""

from typing import Dict, Any
from .client import OPNsenseClient


class SettingsController:
    """Settings Controller - DNSMasq configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'dnsmasq/settings'

    def get(self) -> Dict[str, Any]:
        """Get DNSMasq settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set DNSMasq settings"""
        return self.client.post(f'{self.base}/set', json=data)


class ServiceController:
    """Service Controller - DNSMasq service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'dnsmasq/service'

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure DNSMasq"""
        return self.client.post(f'{self.base}/reconfigure')

    def restart(self) -> Dict[str, Any]:
        """Restart DNSMasq service"""
        return self.client.post(f'{self.base}/restart')

    def status(self) -> Dict[str, Any]:
        """Get DNSMasq service status"""
        return self.client.get(f'{self.base}/status')


class DNSMasqAPI:
    """Main DNSMasq API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize DNSMasq API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.settings = SettingsController(self.client)
        self.service = ServiceController(self.client)
