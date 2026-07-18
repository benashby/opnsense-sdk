"""OPNsense Unbound DNS Resolver API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class ServiceController:
    """Service Controller - Unbound DNS resolver service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'unbound/service'

    def start(self) -> Dict[str, Any]:
        """Start Unbound DNS resolver service"""
        return self.client.post(f'{self.base}/start')

    def stop(self) -> Dict[str, Any]:
        """Stop Unbound DNS resolver service"""
        return self.client.post(f'{self.base}/stop')

    def restart(self) -> Dict[str, Any]:
        """Restart Unbound DNS resolver service"""
        return self.client.post(f'{self.base}/restart')

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure Unbound DNS resolver"""
        return self.client.post(f'{self.base}/reconfigure')

    def status(self) -> Dict[str, Any]:
        """Get Unbound service status"""
        return self.client.get(f'{self.base}/status')

    def dnsbl(self) -> Dict[str, Any]:
        """Get DNS blocklist status"""
        return self.client.get(f'{self.base}/dnsbl')

    def reset_cache(self) -> Dict[str, Any]:
        """Reset DNS cache"""
        return self.client.post(f'{self.base}/cache/flush')

    def list_insecure(self) -> Dict[str, Any]:
        """List insecure zones"""
        return self.client.get(f'{self.base}/listInsecure')

    def list_local_zones(self) -> Dict[str, Any]:
        """List local zones"""
        return self.client.get(f'{self.base}/listLocalZones')

    def list_local_data(self) -> Dict[str, Any]:
        """List local data entries"""
        return self.client.get(f'{self.base}/listLocalData')


class SettingsController:
    """Settings Controller - Unbound resolver configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'unbound/settings'

    def search_acl(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search ACL entries"""
        if search_data:
            return self.client.post(f'{self.base}/searchAcl', json=search_data)
        return self.client.get(f'{self.base}/searchAcl')

    def get_acl(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get ACL details"""
        endpoint = f'{self.base}/getAcl'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_acl(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add ACL entry"""
        return self.client.post(f'{self.base}/addAcl', json=data)

    def set_acl(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update ACL entry"""
        return self.client.post(f'{self.base}/setAcl/{uuid}', json=data)

    def del_acl(self, uuid: str) -> Dict[str, Any]:
        """Delete ACL entry"""
        return self.client.post(f'{self.base}/delAcl/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all Unbound settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set Unbound settings"""
        return self.client.post(f'{self.base}/set', json=data)


class OverrideController:
    """Override Controller - DNS host overrides"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'unbound/settings'

    def search_host_override(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search host overrides"""
        if search_data:
            return self.client.post(f'{self.base}/searchHostOverride', json=search_data)
        return self.client.get(f'{self.base}/searchHostOverride')

    def get_host_override(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get host override details"""
        endpoint = f'{self.base}/getHostOverride'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_host_override(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add host override"""
        return self.client.post(f'{self.base}/addHostOverride', json=data)

    def set_host_override(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update host override"""
        return self.client.post(f'{self.base}/setHostOverride/{uuid}', json=data)

    def del_host_override(self, uuid: str) -> Dict[str, Any]:
        """Delete host override"""
        return self.client.post(f'{self.base}/delHostOverride/{uuid}')

    def toggle_host_override(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle host override"""
        endpoint = f'{self.base}/toggleHostOverride/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def search_host_alias(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search host aliases"""
        if search_data:
            return self.client.post(f'{self.base}/searchHostAlias', json=search_data)
        return self.client.get(f'{self.base}/searchHostAlias')

    def get_host_alias(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get host alias details"""
        endpoint = f'{self.base}/getHostAlias'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)


class DomainController:
    """Domain Controller - DNS domain overrides"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'unbound/settings'

    def search_domain_override(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search domain overrides"""
        if search_data:
            return self.client.post(f'{self.base}/searchDomainOverride', json=search_data)
        return self.client.get(f'{self.base}/searchDomainOverride')

    def get_domain_override(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get domain override details"""
        endpoint = f'{self.base}/getDomainOverride'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_domain_override(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add domain override"""
        return self.client.post(f'{self.base}/addDomainOverride', json=data)

    def set_domain_override(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update domain override"""
        return self.client.post(f'{self.base}/setDomainOverride/{uuid}', json=data)

    def del_domain_override(self, uuid: str) -> Dict[str, Any]:
        """Delete domain override"""
        return self.client.post(f'{self.base}/delDomainOverride/{uuid}')

    def toggle_domain_override(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle domain override"""
        endpoint = f'{self.base}/toggleDomainOverride/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def search_domain(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search domains"""
        if search_data:
            return self.client.post(f'{self.base}/searchDomain', json=search_data)
        return self.client.get(f'{self.base}/searchDomain')

    def get_domain(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get domain details"""
        endpoint = f'{self.base}/getDomain'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)


class ForwardController:
    """Forward Controller - DNS forwarding configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'unbound/settings'

    def search_forward(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DNS forward entries"""
        if search_data:
            return self.client.post(f'{self.base}/searchForward', json=search_data)
        return self.client.get(f'{self.base}/searchForward')

    def get_forward(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DNS forward details"""
        endpoint = f'{self.base}/getForward'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_forward(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add DNS forward entry"""
        return self.client.post(f'{self.base}/addForward', json=data)

    def set_forward(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DNS forward entry"""
        return self.client.post(f'{self.base}/setForward/{uuid}', json=data)

    def del_forward(self, uuid: str) -> Dict[str, Any]:
        """Delete DNS forward entry"""
        return self.client.post(f'{self.base}/delForward/{uuid}')

    def toggle_forward(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle DNS forward entry"""
        endpoint = f'{self.base}/toggleForward/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def search_dot(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DNS over TLS entries"""
        if search_data:
            return self.client.post(f'{self.base}/searchDot', json=search_data)
        return self.client.get(f'{self.base}/searchDot')

    def get_dot(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DNS over TLS details"""
        endpoint = f'{self.base}/getDot'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)


class DotController:
    """DoT Controller - DNS over TLS configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'unbound/settings'

    def search_dot(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DNS over TLS entries"""
        if search_data:
            return self.client.post(f'{self.base}/searchDot', json=search_data)
        return self.client.get(f'{self.base}/searchDot')

    def get_dot(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DNS over TLS details"""
        endpoint = f'{self.base}/getDot'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_dot(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add DNS over TLS entry"""
        return self.client.post(f'{self.base}/addDot', json=data)

    def set_dot(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DNS over TLS entry"""
        return self.client.post(f'{self.base}/setDot/{uuid}', json=data)

    def del_dot(self, uuid: str) -> Dict[str, Any]:
        """Delete DNS over TLS entry"""
        return self.client.post(f'{self.base}/delDot/{uuid}')

    def toggle_dot(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle DNS over TLS entry"""
        endpoint = f'{self.base}/toggleDot/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def search_domain(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DoT domains"""
        if search_data:
            return self.client.post(f'{self.base}/searchDomain', json=search_data)
        return self.client.get(f'{self.base}/searchDomain')

    def get_domain(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DoT domain details"""
        endpoint = f'{self.base}/getDomain'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)


class UnboundAPI:
    """Main Unbound DNS Resolver API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Unbound API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.service = ServiceController(self.client)
        self.settings = SettingsController(self.client)
        self.override = OverrideController(self.client)
        self.domain = DomainController(self.client)
        self.forward = ForwardController(self.client)
        self.dot = DotController(self.client)
