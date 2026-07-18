"""OPNsense Kea DHCP Server API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class Dhcpv4Controller:
    """DHCPv4 Controller - IPv4 DHCP server management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'kea/dhcpv4'

    def search_subnet(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DHCPv4 subnets"""
        if search_data:
            return self.client.post(f'{self.base}/searchSubnet', json=search_data)
        return self.client.get(f'{self.base}/searchSubnet')

    def get_subnet(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DHCPv4 subnet details"""
        endpoint = f'{self.base}/getSubnet'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_subnet(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add DHCPv4 subnet"""
        return self.client.post(f'{self.base}/addSubnet', json=data)

    def set_subnet(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DHCPv4 subnet"""
        return self.client.post(f'{self.base}/setSubnet/{uuid}', json=data)

    def del_subnet(self, uuid: str) -> Dict[str, Any]:
        """Delete DHCPv4 subnet"""
        return self.client.post(f'{self.base}/delSubnet/{uuid}')

    def search_reservation(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DHCPv4 reservations"""
        if search_data:
            return self.client.post(f'{self.base}/searchReservation', json=search_data)
        return self.client.get(f'{self.base}/searchReservation')

    def get_reservation(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DHCPv4 reservation details"""
        endpoint = f'{self.base}/getReservation'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_reservation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add DHCPv4 reservation"""
        return self.client.post(f'{self.base}/addReservation', json=data)

    def set_reservation(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DHCPv4 reservation"""
        return self.client.post(f'{self.base}/setReservation/{uuid}', json=data)

    def del_reservation(self, uuid: str) -> Dict[str, Any]:
        """Delete DHCPv4 reservation"""
        return self.client.post(f'{self.base}/delReservation/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all DHCPv4 settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set DHCPv4 settings"""
        return self.client.post(f'{self.base}/set', json=data)


class Dhcpv6Controller:
    """DHCPv6 Controller - IPv6 DHCP server management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'kea/dhcpv6'

    def search_subnet(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DHCPv6 subnets"""
        if search_data:
            return self.client.post(f'{self.base}/searchSubnet', json=search_data)
        return self.client.get(f'{self.base}/searchSubnet')

    def get_subnet(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DHCPv6 subnet details"""
        endpoint = f'{self.base}/getSubnet'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_subnet(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add DHCPv6 subnet"""
        return self.client.post(f'{self.base}/addSubnet', json=data)

    def set_subnet(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DHCPv6 subnet"""
        return self.client.post(f'{self.base}/setSubnet/{uuid}', json=data)

    def del_subnet(self, uuid: str) -> Dict[str, Any]:
        """Delete DHCPv6 subnet"""
        return self.client.post(f'{self.base}/delSubnet/{uuid}')

    def search_reservation(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DHCPv6 reservations"""
        if search_data:
            return self.client.post(f'{self.base}/searchReservation', json=search_data)
        return self.client.get(f'{self.base}/searchReservation')

    def get_reservation(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DHCPv6 reservation details"""
        endpoint = f'{self.base}/getReservation'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_reservation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add DHCPv6 reservation"""
        return self.client.post(f'{self.base}/addReservation', json=data)

    def set_reservation(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DHCPv6 reservation"""
        return self.client.post(f'{self.base}/setReservation/{uuid}', json=data)

    def del_reservation(self, uuid: str) -> Dict[str, Any]:
        """Delete DHCPv6 reservation"""
        return self.client.post(f'{self.base}/delReservation/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all DHCPv6 settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set DHCPv6 settings"""
        return self.client.post(f'{self.base}/set', json=data)


class LeasesController:
    """Leases Controller - DHCP lease management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'kea/leases4'

    def search_lease(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DHCPv4 leases"""
        if search_data:
            return self.client.post(f'{self.base}/searchLease', json=search_data)
        return self.client.get(f'{self.base}/searchLease')

    def del_lease(self, ip: str) -> Dict[str, Any]:
        """Delete DHCPv4 lease by IP"""
        return self.client.post(f'{self.base}/delLease/{ip}')

    def search_lease6(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DHCPv6 leases"""
        if search_data:
            return self.client.post(f'kea/leases6/searchLease', json=search_data)
        return self.client.get(f'kea/leases6/searchLease')

    def del_lease6(self, ip: str) -> Dict[str, Any]:
        """Delete DHCPv6 lease by IP"""
        return self.client.post(f'kea/leases6/delLease/{ip}')

    def get_leases(self) -> Dict[str, Any]:
        """Get all DHCPv4 leases"""
        return self.client.get(f'{self.base}/searchLease')

    def get_leases6(self) -> Dict[str, Any]:
        """Get all DHCPv6 leases"""
        return self.client.get(f'kea/leases6/searchLease')


class ServiceController:
    """Service Controller - Kea DHCP service management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'kea/service'

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure Kea DHCP service"""
        return self.client.post(f'{self.base}/reconfigure')

    def restart(self) -> Dict[str, Any]:
        """Restart Kea DHCP service"""
        return self.client.post(f'{self.base}/restart')

    def status(self) -> Dict[str, Any]:
        """Get Kea service status"""
        return self.client.get(f'{self.base}/status')

    def stop(self) -> Dict[str, Any]:
        """Stop Kea DHCP service"""
        return self.client.post(f'{self.base}/stop')


class KeaAPI:
    """Main Kea DHCP API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Kea DHCP API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.dhcpv4 = Dhcpv4Controller(self.client)
        self.dhcpv6 = Dhcpv6Controller(self.client)
        self.leases = LeasesController(self.client)
        self.service = ServiceController(self.client)
