"""OPNsense Interfaces API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class OverviewController:
    """Overview Controller - Interface overview and status"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/overview'

    def interfaces_info(self, details: bool = False) -> Dict[str, Any]:
        """
        Get all interface information

        This is critical for discovering the public WAN IP address.

        Args:
            details: Whether to include detailed information (default: False)

        Returns:
            List of all interfaces with status, IP addresses, MAC addresses, etc.
        """
        endpoint = f'{self.base}/interfacesInfo'
        if details:
            endpoint += '/true'
        return self.client.get(endpoint)

    def get_interface(self, identifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Get specific interface details

        Args:
            identifier: Optional interface identifier (e.g., 'wan', 'lan', 'opt1').
                       If not provided, returns all interfaces.

        Returns:
            Interface details including IP, gateway, status, traffic stats
        """
        endpoint = f'{self.base}/getInterface'
        if identifier:
            endpoint += f'/{identifier}'
        return self.client.get(endpoint)

    def reload_interface(self, identifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Restart/reload a specific interface

        Args:
            identifier: Optional interface identifier to reload.
                       If not provided, reloads all interfaces.

        Returns:
            Reload result
        """
        endpoint = f'{self.base}/reloadInterface'
        if identifier:
            endpoint += f'/{identifier}'
        return self.client.get(endpoint)

    def export(self) -> Dict[str, Any]:
        """
        Export interface configuration

        Returns:
            Interface configuration data
        """
        return self.client.get(f'{self.base}/export')

    def flush_arp(self, identifier: str) -> Dict[str, Any]:
        """
        Flush ARP cache for a specific interface

        Args:
            identifier: Interface identifier

        Returns:
            Flush result
        """
        return self.client.post(f'{self.base}/flushArp/{identifier}')


class BridgeSettingsController:
    """Bridge Settings Controller - Network bridge management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/bridge_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search bridge interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get bridge configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new bridge interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update bridge interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete bridge interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all bridge settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply bridge settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure bridges"""
        return self.client.post(f'{self.base}/reconfigure')


class VlanSettingsController:
    """VLAN Settings Controller - VLAN interface management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/vlan_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search VLAN interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get VLAN configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new VLAN interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update VLAN interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete VLAN interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all VLAN settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply VLAN settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure VLANs"""
        return self.client.post(f'{self.base}/reconfigure')


class LaggSettingsController:
    """LAGG Settings Controller - Link aggregation management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/lagg_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search LAGG interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get LAGG configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new LAGG interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update LAGG interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete LAGG interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all LAGG settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply LAGG settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure LAGGs"""
        return self.client.post(f'{self.base}/reconfigure')


class LoopbackSettingsController:
    """Loopback Settings Controller - Loopback interface management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/loopback_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search loopback interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get loopback configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new loopback interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update loopback interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete loopback interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all loopback settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply loopback settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure loopbacks"""
        return self.client.post(f'{self.base}/reconfigure')


class VipSettingsController:
    """VIP Settings Controller - Virtual IP management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/vip_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search virtual IPs"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get VIP configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new virtual IP"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update virtual IP"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete virtual IP"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all VIP settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply VIP settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure VIPs"""
        return self.client.post(f'{self.base}/reconfigure')

    def get_unused_vhid(self) -> Dict[str, Any]:
        """Get unused VHID for CARP"""
        return self.client.get(f'{self.base}/getUnusedVhid')


class VxlanSettingsController:
    """VXLAN Settings Controller - VXLAN tunnel management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/vxlan_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search VXLAN interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get VXLAN configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new VXLAN interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update VXLAN interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete VXLAN interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all VXLAN settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply VXLAN settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure VXLANs"""
        return self.client.post(f'{self.base}/reconfigure')


class GifSettingsController:
    """GIF Settings Controller - GIF tunnel management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/gif_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search GIF interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get GIF configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new GIF interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update GIF interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete GIF interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all GIF settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply GIF settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure GIFs"""
        return self.client.post(f'{self.base}/reconfigure')

    def get_if_options(self) -> Dict[str, Any]:
        """Get interface options for GIF"""
        return self.client.get(f'{self.base}/getIfOptions')


class GreSettingsController:
    """GRE Settings Controller - GRE tunnel management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/gre_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search GRE interfaces"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get GRE configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new GRE interface"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update GRE interface"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete GRE interface"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all GRE settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply GRE settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure GREs"""
        return self.client.post(f'{self.base}/reconfigure')

    def get_if_options(self) -> Dict[str, Any]:
        """Get interface options for GRE"""
        return self.client.get(f'{self.base}/getIfOptions')


class NeighborSettingsController:
    """Neighbor Settings Controller - Static ARP/NDP management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/neighbor_settings'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search neighbor entries"""
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get neighbor configuration"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new neighbor entry"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update neighbor entry"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete neighbor entry"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all neighbor settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply neighbor settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure neighbors"""
        return self.client.post(f'{self.base}/reconfigure')


class SettingsController:
    """Settings Controller - Global interface settings"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'interfaces/settings'

    def get(self) -> Dict[str, Any]:
        """Get global interface settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply global interface settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure interfaces"""
        return self.client.post(f'{self.base}/reconfigure')


class InterfacesAPI:
    """Main Interfaces API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Interfaces API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.overview = OverviewController(self.client)
        self.bridge = BridgeSettingsController(self.client)
        self.vlan = VlanSettingsController(self.client)
        self.lagg = LaggSettingsController(self.client)
        self.loopback = LoopbackSettingsController(self.client)
        self.vip = VipSettingsController(self.client)
        self.vxlan = VxlanSettingsController(self.client)
        self.gif = GifSettingsController(self.client)
        self.gre = GreSettingsController(self.client)
        self.neighbor = NeighborSettingsController(self.client)
        self.settings = SettingsController(self.client)
