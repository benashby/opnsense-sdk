"""OPNsense IDS/IPS (Suricata) API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class SettingsController:
    """Settings Controller - IDS/IPS configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ids/settings'

    def search_user_rule(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search user-defined IDS rules

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching user rules
        """
        if search_data:
            return self.client.post(f'{self.base}/searchUserRule', json=search_data)
        return self.client.get(f'{self.base}/searchUserRule')

    def get_user_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get user-defined IDS rule details

        Args:
            uuid: Optional rule UUID

        Returns:
            Rule details
        """
        endpoint = f'{self.base}/getUserRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_user_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new user-defined IDS rule

        Args:
            data: Rule configuration data

        Returns:
            Created rule UUID
        """
        return self.client.post(f'{self.base}/addUserRule', json=data)

    def set_user_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update user-defined IDS rule

        Args:
            uuid: Rule UUID
            data: Rule configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setUserRule/{uuid}', json=data)

    def del_user_rule(self, uuid: str) -> Dict[str, Any]:
        """
        Delete user-defined IDS rule

        Args:
            uuid: Rule UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delUserRule/{uuid}')

    def toggle_user_rule(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle user-defined IDS rule enabled/disabled

        Args:
            uuid: Rule UUID
            enabled: Optional specific state (True/False)

        Returns:
            Toggle result
        """
        endpoint = f'{self.base}/toggleUserRule/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def get(self) -> Dict[str, Any]:
        """
        Get all IDS settings

        Returns:
            IDS settings data
        """
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set IDS settings

        Args:
            data: IDS settings data

        Returns:
            Set result
        """
        return self.client.post(f'{self.base}/set', json=data)


class ServiceController:
    """Service Controller - IDS/IPS service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'ids/service'

    def start(self) -> Dict[str, Any]:
        """
        Start IDS/IPS service

        Returns:
            Start result
        """
        return self.client.post(f'{self.base}/start')

    def stop(self) -> Dict[str, Any]:
        """
        Stop IDS/IPS service

        Returns:
            Stop result
        """
        return self.client.post(f'{self.base}/stop')

    def restart(self) -> Dict[str, Any]:
        """
        Restart IDS/IPS service

        Returns:
            Restart result
        """
        return self.client.post(f'{self.base}/restart')

    def reconfigure(self) -> Dict[str, Any]:
        """
        Reconfigure IDS/IPS service

        Returns:
            Reconfigure result
        """
        return self.client.post(f'{self.base}/reconfigure')

    def status(self) -> Dict[str, Any]:
        """
        Get IDS/IPS service status

        Returns:
            Service status
        """
        return self.client.get(f'{self.base}/status')

    def reload_rules(self) -> Dict[str, Any]:
        """
        Reload IDS rules

        Returns:
            Reload result
        """
        return self.client.post(f'{self.base}/reloadRules')

    def update_rules(self) -> Dict[str, Any]:
        """
        Update IDS rules from remote sources

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/updateRules')


class IDSAPI:
    """Main IDS/IPS (Suricata) API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize IDS/IPS API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.settings = SettingsController(self.client)
        self.service = ServiceController(self.client)
