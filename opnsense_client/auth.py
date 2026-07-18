"""OPNsense Auth API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class GroupAPI:
    """Group Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'auth/group'

    def add(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new group"""
        return self.client.post(f'{self.base}/add', json=data)

    def delete(self, uuid: str) -> Dict[str, Any]:
        """Remove specified group"""
        return self.client.post(f'{self.base}/del/{uuid}')

    def get(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Retrieve group(s)"""
        endpoint = f'{self.base}/get'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def search(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Query groups"""
        if search_data:
            return self.client.post(f'{self.base}/search', json=search_data)
        return self.client.get(f'{self.base}/search')

    def set(self, uuid: Optional[str], data: Dict[str, Any]) -> Dict[str, Any]:
        """Modify group settings"""
        endpoint = f'{self.base}/set'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.post(endpoint, json=data)


class PrivAPI:
    """Privilege Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'auth/priv'

    def get(self) -> Dict[str, Any]:
        """Fetch privileges"""
        return self.client.get(f'{self.base}/get')

    def get_item(self, item_id: str) -> Dict[str, Any]:
        """Get specific privilege"""
        return self.client.get(f'{self.base}/get_item/{item_id}')

    def search(self) -> Dict[str, Any]:
        """Search privileges"""
        return self.client.get(f'{self.base}/search')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update privileges"""
        return self.client.post(f'{self.base}/set', json=data)

    def set_item(self, item_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Modify single privilege"""
        return self.client.post(f'{self.base}/set_item/{item_id}', json=data)


class UserAPI:
    """User Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'auth/user'

    def add(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new user"""
        return self.client.post(f'{self.base}/add', json=data)

    def add_api_key(self, username: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate API key for user"""
        return self.client.post(f'{self.base}/add_api_key/{username}', json=data or {})

    def delete(self, uuid: str) -> Dict[str, Any]:
        """Remove user"""
        return self.client.post(f'{self.base}/del/{uuid}')

    def delete_api_key(self, key_id: str) -> Dict[str, Any]:
        """Revoke API key"""
        return self.client.post(f'{self.base}/del_api_key/{key_id}')

    def download(self) -> Dict[str, Any]:
        """Export user data"""
        return self.client.get(f'{self.base}/download')

    def get(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Retrieve user(s)"""
        endpoint = f'{self.base}/get'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def new_otp_seed(self) -> Dict[str, Any]:
        """Generate OTP seed"""
        return self.client.get(f'{self.base}/new_otp_seed')

    def search(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Query users"""
        if search_data:
            return self.client.post(f'{self.base}/search', json=search_data)
        return self.client.get(f'{self.base}/search')

    def search_api_key(self) -> Dict[str, Any]:
        """List API keys"""
        return self.client.get(f'{self.base}/search_api_key')

    def set(self, uuid: Optional[str], data: Dict[str, Any]) -> Dict[str, Any]:
        """Update user settings"""
        endpoint = f'{self.base}/set'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.post(endpoint, json=data)

    def upload(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Import user data"""
        return self.client.post(f'{self.base}/upload', json=data)


class AuthAPI:
    """Main Auth API wrapper combining all controllers"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Auth API

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)

        # Initialize all controllers
        self.group = GroupAPI(self.client)
        self.priv = PrivAPI(self.client)
        self.user = UserAPI(self.client)
