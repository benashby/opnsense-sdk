"""OPNsense Captive Portal API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class AccessController:
    """Access Controller - Captive portal access management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'captiveportal/access'

    def logon(self, zone: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Logon to captive portal

        Args:
            zone: Zone identifier
            data: Logon credentials

        Returns:
            Logon result
        """
        return self.client.post(f'{self.base}/logon/{zone}', json=data)

    def logoff(self, zone: str, session_id: str) -> Dict[str, Any]:
        """
        Logoff from captive portal

        Args:
            zone: Zone identifier
            session_id: Session identifier

        Returns:
            Logoff result
        """
        return self.client.post(f'{self.base}/logoff/{zone}/{session_id}')

    def status(self, zone: str) -> Dict[str, Any]:
        """
        Get captive portal status

        Args:
            zone: Zone identifier

        Returns:
            Portal status
        """
        return self.client.get(f'{self.base}/status/{zone}')


class ServiceController:
    """Service Controller - Captive portal service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'captiveportal/service'

    def search_sessions(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search active sessions

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with active sessions
        """
        if search_data:
            return self.client.post(f'{self.base}/searchSessions', json=search_data)
        return self.client.get(f'{self.base}/searchSessions')

    def disconnect(self, session_id: str) -> Dict[str, Any]:
        """
        Disconnect session

        Args:
            session_id: Session identifier

        Returns:
            Disconnect result
        """
        return self.client.post(f'{self.base}/disconnect/{session_id}')

    def reconfigure(self) -> Dict[str, Any]:
        """
        Reconfigure captive portal

        Returns:
            Reconfigure result
        """
        return self.client.post(f'{self.base}/reconfigure')

    def restart(self) -> Dict[str, Any]:
        """
        Restart captive portal service

        Returns:
            Restart result
        """
        return self.client.post(f'{self.base}/restart')

    def status(self) -> Dict[str, Any]:
        """
        Get service status

        Returns:
            Service status
        """
        return self.client.get(f'{self.base}/status')


class CaptivePortalAPI:
    """Main Captive Portal API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Captive Portal API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.access = AccessController(self.client)
        self.service = ServiceController(self.client)
