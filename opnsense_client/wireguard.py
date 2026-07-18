"""OPNsense WireGuard VPN API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class ClientController:
    """Client Controller - WireGuard client/peer management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'wireguard/client'

    def search_client(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search WireGuard clients

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching clients
        """
        if search_data:
            return self.client.post(f'{self.base}/searchClient', json=search_data)
        return self.client.get(f'{self.base}/searchClient')

    def get_client(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get WireGuard client details

        Args:
            uuid: Optional client UUID

        Returns:
            Client details
        """
        endpoint = f'{self.base}/getClient'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_client(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new WireGuard client

        Args:
            data: Client configuration data

        Returns:
            Created client UUID
        """
        return self.client.post(f'{self.base}/addClient', json=data)

    def set_client(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update WireGuard client

        Args:
            uuid: Client UUID
            data: Client configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setClient/{uuid}', json=data)

    def del_client(self, uuid: str) -> Dict[str, Any]:
        """
        Delete WireGuard client

        Args:
            uuid: Client UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delClient/{uuid}')

    def toggle_client(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle WireGuard client enabled/disabled

        Args:
            uuid: Client UUID
            enabled: Optional specific state (True/False)

        Returns:
            Toggle result
        """
        endpoint = f'{self.base}/toggleClient/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def get(self) -> Dict[str, Any]:
        """
        Get all WireGuard client settings

        Returns:
            Client settings data
        """
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set WireGuard client settings

        Args:
            data: Client settings data

        Returns:
            Set result
        """
        return self.client.post(f'{self.base}/set', json=data)


class ServerController:
    """Server Controller - WireGuard server/interface management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'wireguard/server'

    def search_server(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search WireGuard servers

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching servers
        """
        if search_data:
            return self.client.post(f'{self.base}/searchServer', json=search_data)
        return self.client.get(f'{self.base}/searchServer')

    def get_server(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get WireGuard server details

        Args:
            uuid: Optional server UUID

        Returns:
            Server details
        """
        endpoint = f'{self.base}/getServer'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_server(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new WireGuard server

        Args:
            data: Server configuration data

        Returns:
            Created server UUID
        """
        return self.client.post(f'{self.base}/addServer', json=data)

    def set_server(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update WireGuard server

        Args:
            uuid: Server UUID
            data: Server configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setServer/{uuid}', json=data)

    def del_server(self, uuid: str) -> Dict[str, Any]:
        """
        Delete WireGuard server

        Args:
            uuid: Server UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delServer/{uuid}')

    def toggle_server(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle WireGuard server enabled/disabled

        Args:
            uuid: Server UUID
            enabled: Optional specific state (True/False)

        Returns:
            Toggle result
        """
        endpoint = f'{self.base}/toggleServer/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def get(self) -> Dict[str, Any]:
        """
        Get all WireGuard server settings

        Returns:
            Server settings data
        """
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set WireGuard server settings

        Args:
            data: Server settings data

        Returns:
            Set result
        """
        return self.client.post(f'{self.base}/set', json=data)


class ServiceController:
    """Service Controller - WireGuard service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'wireguard/service'

    def show(self) -> Dict[str, Any]:
        """
        Show WireGuard service status and configuration

        Returns:
            Service status
        """
        return self.client.get(f'{self.base}/show')

    def reconfigure(self) -> Dict[str, Any]:
        """
        Reconfigure WireGuard service

        Returns:
            Reconfigure result
        """
        return self.client.post(f'{self.base}/reconfigure')

    def restart(self) -> Dict[str, Any]:
        """
        Restart WireGuard service

        Returns:
            Restart result
        """
        return self.client.post(f'{self.base}/restart')

    def stop(self) -> Dict[str, Any]:
        """
        Stop WireGuard service

        Returns:
            Stop result
        """
        return self.client.post(f'{self.base}/stop')


class WireGuardAPI:
    """Main WireGuard VPN API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize WireGuard API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.client_ctrl = ClientController(self.client)
        self.server = ServerController(self.client)
        self.service = ServiceController(self.client)
