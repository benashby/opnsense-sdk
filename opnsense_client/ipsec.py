"""OPNsense IPSec VPN API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class ConnectionsController:
    """Connections Controller - IPSec connection management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ipsec/connections'

    def search_connection(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search IPSec connections

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching connections
        """
        if search_data:
            return self.client.post(f'{self.base}/searchConnection', json=search_data)
        return self.client.get(f'{self.base}/searchConnection')

    def get_connection(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get IPSec connection details

        Args:
            uuid: Optional connection UUID

        Returns:
            Connection details
        """
        endpoint = f'{self.base}/getConnection'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_connection(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new IPSec connection

        Args:
            data: Connection configuration data

        Returns:
            Created connection UUID
        """
        return self.client.post(f'{self.base}/addConnection', json=data)

    def set_connection(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update IPSec connection

        Args:
            uuid: Connection UUID
            data: Connection configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setConnection/{uuid}', json=data)

    def del_connection(self, uuid: str) -> Dict[str, Any]:
        """
        Delete IPSec connection

        Args:
            uuid: Connection UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delConnection/{uuid}')

    def toggle_connection(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle IPSec connection enabled/disabled

        Args:
            uuid: Connection UUID
            enabled: Optional specific state (True/False)

        Returns:
            Toggle result
        """
        endpoint = f'{self.base}/toggleConnection/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def get(self) -> Dict[str, Any]:
        """
        Get all IPSec connection settings

        Returns:
            Connection settings data
        """
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set IPSec connection settings

        Args:
            data: Connection settings data

        Returns:
            Set result
        """
        return self.client.post(f'{self.base}/set', json=data)


class LeasesController:
    """Leases Controller - IPSec address lease tracking"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ipsec/leases'

    def search_pools(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search IPSec address pools

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with address pools
        """
        if search_data:
            return self.client.post(f'{self.base}/searchPools', json=search_data)
        return self.client.get(f'{self.base}/searchPools')

    def search_leases(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search IPSec address leases

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with address leases
        """
        if search_data:
            return self.client.post(f'{self.base}/searchLeases', json=search_data)
        return self.client.get(f'{self.base}/searchLeases')

    def pools(self) -> Dict[str, Any]:
        """
        Get all IPSec address pools

        Returns:
            All configured address pools
        """
        return self.client.get(f'{self.base}/pools')


class SessionsController:
    """Sessions Controller - Active IPSec session management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ipsec/sessions'

    def search_sessions(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search active IPSec sessions

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with active sessions
        """
        if search_data:
            return self.client.post(f'{self.base}/searchSessions', json=search_data)
        return self.client.get(f'{self.base}/searchSessions')

    def connect(self, connection_id: str) -> Dict[str, Any]:
        """
        Initiate IPSec connection

        Args:
            connection_id: Connection identifier to start

        Returns:
            Connection result
        """
        return self.client.post(f'{self.base}/connect/{connection_id}')


class TunnelController:
    """Tunnel Controller - IPSec Phase 1 and Phase 2 tunnel configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ipsec/tunnel'

    def search_phase1(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search IPSec Phase 1 configurations

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with Phase 1 entries
        """
        if search_data:
            return self.client.post(f'{self.base}/searchPhase1', json=search_data)
        return self.client.get(f'{self.base}/searchPhase1')

    def search_phase2(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search IPSec Phase 2 configurations

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with Phase 2 entries
        """
        if search_data:
            return self.client.post(f'{self.base}/searchPhase2', json=search_data)
        return self.client.get(f'{self.base}/searchPhase2')

    def get_phase1(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get IPSec Phase 1 details

        Args:
            uuid: Optional Phase 1 UUID

        Returns:
            Phase 1 configuration
        """
        endpoint = f'{self.base}/getPhase1'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def get_phase2(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get IPSec Phase 2 details

        Args:
            uuid: Optional Phase 2 UUID

        Returns:
            Phase 2 configuration
        """
        endpoint = f'{self.base}/getPhase2'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_phase1(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new IPSec Phase 1

        Args:
            data: Phase 1 configuration data

        Returns:
            Created Phase 1 UUID
        """
        return self.client.post(f'{self.base}/addPhase1', json=data)

    def add_phase2(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new IPSec Phase 2

        Args:
            data: Phase 2 configuration data

        Returns:
            Created Phase 2 UUID
        """
        return self.client.post(f'{self.base}/addPhase2', json=data)

    def del_phase1(self, uuid: str) -> Dict[str, Any]:
        """
        Delete IPSec Phase 1

        Args:
            uuid: Phase 1 UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delPhase1/{uuid}')

    def del_phase2(self, uuid: str) -> Dict[str, Any]:
        """
        Delete IPSec Phase 2

        Args:
            uuid: Phase 2 UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delPhase2/{uuid}')


class IPSecAPI:
    """Main IPSec VPN API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize IPSec API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.connections = ConnectionsController(self.client)
        self.leases = LeasesController(self.client)
        self.sessions = SessionsController(self.client)
        self.tunnel = TunnelController(self.client)
