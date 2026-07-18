"""OPNsense Firmware API wrapper"""

from typing import Dict, Any
from .client import OPNsenseClient


class InfoController:
    """Info Controller - Firmware information"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'core/firmware'

    def status(self) -> Dict[str, Any]:
        """Get firmware status"""
        return self.client.get(f'{self.base}/status')

    def check(self) -> Dict[str, Any]:
        """Check for firmware updates"""
        return self.client.post(f'{self.base}/check')

    def info(self) -> Dict[str, Any]:
        """Get firmware information"""
        return self.client.get(f'{self.base}/info')


class FirmwareAPI:
    """Main Firmware API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Firmware API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.info = InfoController(self.client)
