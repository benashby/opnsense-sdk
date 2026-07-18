"""OPNsense Routing API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class RoutesController:
    """Routes Controller - Static route management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'routes/routes'

    def search_route(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search static routes

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching routes
        """
        if search_data:
            return self.client.post(f'{self.base}/searchRoute', json=search_data)
        return self.client.get(f'{self.base}/searchRoute')

    def get_route(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get static route details

        Args:
            uuid: Optional route UUID

        Returns:
            Route details
        """
        endpoint = f'{self.base}/getRoute'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_route(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new static route

        Args:
            data: Route configuration data

        Returns:
            Created route UUID
        """
        return self.client.post(f'{self.base}/addRoute', json=data)

    def set_route(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update static route

        Args:
            uuid: Route UUID
            data: Route configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setRoute/{uuid}', json=data)

    def del_route(self, uuid: str) -> Dict[str, Any]:
        """
        Delete static route

        Args:
            uuid: Route UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delRoute/{uuid}')


class SettingsController:
    """Settings Controller - Gateway configuration (routing module)"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'routing/settings'

    def search_gateway(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search gateways

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching gateways
        """
        if search_data:
            return self.client.post(f'{self.base}/searchGateway', json=search_data)
        return self.client.get(f'{self.base}/searchGateway')

    def get_gateway(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get gateway details

        Args:
            uuid: Optional gateway UUID

        Returns:
            Gateway details
        """
        endpoint = f'{self.base}/getGateway'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_gateway(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new gateway

        Args:
            data: Gateway configuration data

        Returns:
            Created gateway UUID
        """
        return self.client.post(f'{self.base}/addGateway', json=data)

    def set_gateway(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update gateway

        Args:
            uuid: Gateway UUID
            data: Gateway configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setGateway/{uuid}', json=data)

    def del_gateway(self, uuid: str) -> Dict[str, Any]:
        """
        Delete gateway

        Args:
            uuid: Gateway UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delGateway/{uuid}')

    def toggle_gateway(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle a gateway's enabled state, or set it explicitly.

        Args:
            uuid: Gateway UUID
            enabled: If given, force enabled (True) or disabled (False).
                     If omitted, invert the current state.

        Returns:
            Toggle result (includes 'changed' and 'result')
        """
        endpoint = f'{self.base}/toggleGateway/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def get(self) -> Dict[str, Any]:
        """
        Get all routing settings

        Returns:
            Routing settings data
        """
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set routing settings

        Args:
            data: Routing settings data

        Returns:
            Set result
        """
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """
        Reconfigure routing

        Returns:
            Reconfigure result
        """
        return self.client.post(f'{self.base}/reconfigure')


class GroupSettingsController:
    """Group Settings Controller - Gateway group management (routing module)

    Maps to OPNsense's routing/group_settings API (GroupSettingsController).
    Note: this controller is only present in newer OPNsense releases; older
    versions return 404. Endpoint path follows OPNsense's snake_case controller
    naming convention (GroupSettings -> group_settings).
    """

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'routing/group_settings'

    def search_group(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search gateway groups"""
        if search_data:
            return self.client.post(f'{self.base}/search', json=search_data)
        return self.client.get(f'{self.base}/search')

    def get_group(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get gateway group details (or the template when uuid is omitted)"""
        endpoint = f'{self.base}/get'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_group(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new gateway group"""
        return self.client.post(f'{self.base}/add', json=data)

    def set_group(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing gateway group"""
        return self.client.post(f'{self.base}/set/{uuid}', json=data)

    def del_group(self, uuid: str) -> Dict[str, Any]:
        """Delete a gateway group"""
        return self.client.post(f'{self.base}/del/{uuid}')

    def reconfigure(self) -> Dict[str, Any]:
        """Apply gateway group configuration"""
        return self.client.post(f'{self.base}/reconfigure')


class RoutingAPI:
    """Main Routing API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Routing API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.routes = RoutesController(self.client)
        self.settings = SettingsController(self.client)
        self.groups = GroupSettingsController(self.client)
