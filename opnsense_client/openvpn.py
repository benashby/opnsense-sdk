"""OPNsense OpenVPN API wrapper"""

from typing import Optional, Dict, Any, TYPE_CHECKING
from .client import OPNsenseClient

if TYPE_CHECKING:
    from .trust import TrustAPI
    from .interfaces import InterfacesAPI


class ClientOverwritesAPI:
    """Client Overwrites Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'openvpn/client_overwrites'

    def add(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add client overwrite"""
        return self.client.post(f'{self.base}/add', json=data)

    def delete(self, uuid: str) -> Dict[str, Any]:
        """Delete client overwrite by UUID"""
        return self.client.post(f'{self.base}/del/{uuid}')

    def get(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get client overwrite(s)"""
        endpoint = f'{self.base}/get'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def search(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search client overwrites"""
        if search_data:
            return self.client.post(f'{self.base}/search', json=search_data)
        return self.client.get(f'{self.base}/search')

    def set(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update client overwrite"""
        return self.client.post(f'{self.base}/set/{uuid}', json=data)

    def toggle(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle client overwrite"""
        endpoint = f'{self.base}/toggle/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)


class ExportAPI:
    """Export Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'openvpn/export'

    def get_accounts(self, vpnid: Optional[str] = None) -> Dict[str, Any]:
        """Get VPN accounts"""
        endpoint = f'{self.base}/accounts'
        if vpnid:
            endpoint += f'/{vpnid}'
        return self.client.get(endpoint)

    def download_config(self, vpnid: str, certref: Optional[str] = None) -> Dict[str, Any]:
        """Download VPN configuration"""
        endpoint = f'{self.base}/download/{vpnid}'
        if certref:
            endpoint += f'/{certref}'
        return self.client.post(endpoint)

    def get_providers(self) -> Dict[str, Any]:
        """Get VPN providers"""
        return self.client.get(f'{self.base}/providers')

    def store_presets(self, vpnid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Store VPN presets"""
        return self.client.post(f'{self.base}/store_presets/{vpnid}', json=data)

    def get_templates(self) -> Dict[str, Any]:
        """Get VPN templates"""
        return self.client.get(f'{self.base}/templates')

    def validate_presets(self, vpnid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate VPN presets"""
        return self.client.post(f'{self.base}/validate_presets/{vpnid}', json=data)


class InstancesAPI:
    """Instances Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'openvpn/instances'

    def add(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add OpenVPN instance"""
        return self.client.post(f'{self.base}/add', json=data)

    def add_static_key(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add static key"""
        return self.client.post(f'{self.base}/add_static_key', json=data)

    def delete(self, uuid: str) -> Dict[str, Any]:
        """Delete instance by UUID"""
        return self.client.post(f'{self.base}/del/{uuid}')

    def delete_static_key(self, uuid: str) -> Dict[str, Any]:
        """Delete static key by UUID"""
        return self.client.post(f'{self.base}/del_static_key/{uuid}')

    def generate_key(self, key_type: str = 'secret') -> Dict[str, Any]:
        """Generate key"""
        return self.client.get(f'{self.base}/gen_key/{key_type}')

    def get(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get instance details"""
        endpoint = f'{self.base}/get'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def get_static_key(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get static key details"""
        endpoint = f'{self.base}/get_static_key'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def search(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search instances"""
        if search_data:
            return self.client.post(f'{self.base}/search', json=search_data)
        return self.client.get(f'{self.base}/search')

    def search_static_key(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search static keys"""
        if search_data:
            return self.client.post(f'{self.base}/search_static_key', json=search_data)
        return self.client.get(f'{self.base}/search_static_key')

    def set(self, uuid: Optional[str], data: Dict[str, Any]) -> Dict[str, Any]:
        """Update instance"""
        endpoint = f'{self.base}/set'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.post(endpoint, json=data)

    def set_static_key(self, uuid: Optional[str], data: Dict[str, Any]) -> Dict[str, Any]:
        """Update static key"""
        endpoint = f'{self.base}/set_static_key'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.post(endpoint, json=data)

    def toggle(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle instance"""
        endpoint = f'{self.base}/toggle/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)


class ServiceAPI:
    """Service Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'openvpn/service'

    def kill_session(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Kill OpenVPN session"""
        return self.client.post(f'{self.base}/kill_session', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure OpenVPN service"""
        return self.client.post(f'{self.base}/reconfigure')

    def restart_service(self, service_id: Optional[str] = None) -> Dict[str, Any]:
        """Restart OpenVPN service"""
        endpoint = f'{self.base}/restart_service'
        if service_id:
            endpoint += f'/{service_id}'
        return self.client.post(endpoint)

    def search_routes(self) -> Dict[str, Any]:
        """Search OpenVPN routes"""
        return self.client.get(f'{self.base}/search_routes')

    def search_sessions(self) -> Dict[str, Any]:
        """Search OpenVPN sessions"""
        return self.client.get(f'{self.base}/search_sessions')

    def start_service(self, service_id: Optional[str] = None) -> Dict[str, Any]:
        """Start OpenVPN service"""
        endpoint = f'{self.base}/start_service'
        if service_id:
            endpoint += f'/{service_id}'
        return self.client.post(endpoint)

    def stop_service(self, service_id: Optional[str] = None) -> Dict[str, Any]:
        """Stop OpenVPN service"""
        endpoint = f'{self.base}/stop_service'
        if service_id:
            endpoint += f'/{service_id}'
        return self.client.post(endpoint)


class OpenVPNAPI:
    """Main OpenVPN API wrapper combining all controllers"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize OpenVPN API

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)

        # Initialize all controllers
        self.client_overwrites = ClientOverwritesAPI(self.client)
        self.export = ExportAPI(self.client)
        self.instances = InstancesAPI(self.client)
        self.service = ServiceAPI(self.client)

    def generate_ovpn_file(
        self,
        instance_uuid: str,
        cert_uuid: str,
        trust_api: 'TrustAPI',
        server_address: Optional[str] = None,
        interfaces_api: Optional['InterfacesAPI'] = None,
        template: str = "default"
    ) -> str:
        """
        Generate complete .ovpn file for a client

        Convenience wrapper around OVPNGenerator.

        Args:
            instance_uuid: OpenVPN instance UUID
            cert_uuid: Client certificate UUID
            trust_api: TrustAPI instance (required)
            server_address: Server IP/hostname (auto-detected if interfaces_api provided)
            interfaces_api: InterfacesAPI for auto-detecting public IP
            template: 'default', 'minimal', or 'verbose'

        Returns:
            Complete .ovpn file content as string

        Raises:
            OVPNGenerationError: If generation fails
        """
        from .ovpn_generator import OVPNGenerator

        generator = OVPNGenerator(self, trust_api, interfaces_api)
        return generator.generate_client_config(
            instance_uuid, cert_uuid, server_address, template
        )
