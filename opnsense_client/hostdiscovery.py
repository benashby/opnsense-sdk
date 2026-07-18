"""OPNsense Host Discovery API wrapper"""

from typing import Dict, Any
from .client import OPNsenseClient


class ServiceController:
    """Service Controller - Host discovery service"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'hostdiscovery/service'

    def scan(self) -> Dict[str, Any]:
        """Scan for hosts on the network"""
        return self.client.post(f'{self.base}/scan')

    def status(self) -> Dict[str, Any]:
        """Get scan status"""
        return self.client.get(f'{self.base}/status')


class HostDiscoveryAPI:
    """Main Host Discovery API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Host Discovery API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.service = ServiceController(self.client)
