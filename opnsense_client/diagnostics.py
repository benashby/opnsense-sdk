"""OPNsense Diagnostics API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class FirewallController:
    """Firewall Diagnostics Controller - Logs and state tables"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/firewall'

    def log(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        View firewall logs

        Args:
            search_data: Optional search parameters (e.g., {'action': 'block', 'limit': 50})

        Returns:
            Firewall log entries
        """
        if search_data:
            return self.client.post(f'{self.base}/log', json=search_data)
        return self.client.get(f'{self.base}/log')

    def query_states(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Query active firewall connection states

        Args:
            search_data: Optional search parameters (e.g., {'filter': 'openvpn'})

        Returns:
            Active connection states
        """
        if search_data:
            return self.client.post(f'{self.base}/queryStates', json=search_data)
        return self.client.get(f'{self.base}/queryStates')

    def pf_states(self) -> Dict[str, Any]:
        """
        Get all PF (packet filter) states

        Returns:
            All firewall states
        """
        return self.client.get(f'{self.base}/pfStates')

    def pf_statistics(self) -> Dict[str, Any]:
        """
        Get firewall statistics

        Returns:
            Firewall packet/byte statistics
        """
        return self.client.get(f'{self.base}/pfStatistics')

    def list_rule_ids(self) -> Dict[str, Any]:
        """
        List all firewall rule identifiers

        Returns:
            List of rule IDs
        """
        return self.client.get(f'{self.base}/listRuleIds')

    def stream_log(self) -> Dict[str, Any]:
        """
        Get firewall log snapshot

        Note: Real-time streaming not yet implemented.
              This returns a snapshot of current logs.

        Returns:
            Current firewall logs
        """
        return self.client.get(f'{self.base}/stream')


class InterfaceController:
    """Interface Diagnostics Controller - Network interface information"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/interface'

    def get_interface_config(self, identifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Get interface configuration

        Args:
            identifier: Optional interface identifier (e.g., 'wan', 'lan')

        Returns:
            Interface configuration details
        """
        endpoint = f'{self.base}/getInterfaceConfig'
        if identifier:
            endpoint += f'/{identifier}'
        return self.client.get(endpoint)

    def get_interface_names(self) -> Dict[str, Any]:
        """
        Get list of interface names

        Returns:
            Dictionary of interface names and identifiers
        """
        return self.client.get(f'{self.base}/getInterfaceNames')

    def get_routes(self, filter_param: Optional[str] = None) -> Dict[str, Any]:
        """
        View routing table

        Args:
            filter_param: Optional filter for routes (e.g., 'inet' or 'inet6')

        Returns:
            Routing table entries
        """
        endpoint = f'{self.base}/getRoutes'
        if filter_param:
            endpoint += f'/{filter_param}'
        return self.client.get(endpoint)

    def get_arp(self) -> Dict[str, Any]:
        """
        Get ARP table

        Returns:
            ARP table entries
        """
        return self.client.get(f'{self.base}/getArp')

    def search_arp(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search ARP table entries

        Args:
            search_data: Optional search parameters

        Returns:
            Matching ARP entries
        """
        if search_data:
            return self.client.post(f'{self.base}/searchArp', json=search_data)
        return self.client.get(f'{self.base}/searchArp')

    def get_ndp(self) -> Dict[str, Any]:
        """
        Get NDP (Neighbor Discovery Protocol) table for IPv6

        Returns:
            NDP table entries
        """
        return self.client.get(f'{self.base}/getNdp')

    def flush_arp(self, ip: Optional[str] = None) -> Dict[str, Any]:
        """
        Flush ARP table entries

        Args:
            ip: Optional specific IP to flush. If not provided, flushes all.

        Returns:
            Flush result
        """
        endpoint = f'{self.base}/flushArp'
        if ip:
            endpoint += f'/{ip}'
        return self.client.post(endpoint)


class SystemController:
    """System Diagnostics Controller - System information"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/system'

    def system_information(self) -> Dict[str, Any]:
        """
        Get system information

        Returns:
            System details including hostname, version, uptime, etc.
        """
        return self.client.get(f'{self.base}/systemInformation')

    def system_resources(self) -> Dict[str, Any]:
        """
        Get system resource usage

        Returns:
            CPU, memory, disk usage statistics
        """
        return self.client.get(f'{self.base}/systemResources')


class ActivityController:
    """Activity Controller - System activity monitoring"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/activity'

    def get_activity(self) -> Dict[str, Any]:
        """Get system activity"""
        return self.client.get(f'{self.base}/getActivity')


class NetworkInsightController:
    """Network Insight Controller - Advanced network diagnostics"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/networkinsight'

    def get_interfaces(self) -> Dict[str, Any]:
        """Get available interfaces for insight"""
        return self.client.get(f'{self.base}/getInterfaces')

    def get_metadata(self, provider: str) -> Dict[str, Any]:
        """Get metadata for provider"""
        return self.client.get(f'{self.base}/getMetadata/{provider}')

    def get_providers(self) -> Dict[str, Any]:
        """Get available insight providers"""
        return self.client.get(f'{self.base}/getProviders')

    def get_services(self) -> Dict[str, Any]:
        """Get available services"""
        return self.client.get(f'{self.base}/getServices')

    def timeseries(self, provider: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get timeseries data"""
        return self.client.post(f'{self.base}/timeseries/{provider}', json=data)

    def top_details(self, provider: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get top details"""
        return self.client.post(f'{self.base}/top_details/{provider}', json=data)


class CpuUsageController:
    """CPU Usage Controller - CPU usage statistics"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/cpu_usage'

    def get_cpu_usage(self) -> Dict[str, Any]:
        """Get CPU usage data"""
        return self.client.get(f'{self.base}/getCPUUsage')


class DnsController:
    """DNS Controller - DNS lookup utilities"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/dns'

    def lookup(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform DNS lookup"""
        return self.client.post(f'{self.base}/lookup', json=data)

    def reverse_lookup(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform reverse DNS lookup"""
        return self.client.post(f'{self.base}/reverseLookup', json=data)


class DnsDiagnosticsController:
    """DNS Diagnostics Controller - Advanced DNS diagnostics"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/dns_diagnostics'

    def query_dns(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Query DNS"""
        return self.client.post(f'{self.base}/queryDns', json=data)

    def query_txt(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Query TXT records"""
        return self.client.post(f'{self.base}/queryTxt', json=data)

    def query_mx(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Query MX records"""
        return self.client.post(f'{self.base}/queryMx', json=data)

    def query_soa(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Query SOA records"""
        return self.client.post(f'{self.base}/querySoa', json=data)


class LvtemplateController:
    """Logging Template Controller - Log view templates"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/lvtemplate'

    def search_template(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search log templates"""
        if search_data:
            return self.client.post(f'{self.base}/searchTemplate', json=search_data)
        return self.client.get(f'{self.base}/searchTemplate')

    def get_template(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get log template"""
        endpoint = f'{self.base}/getTemplate'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_template(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add log template"""
        return self.client.post(f'{self.base}/addTemplate', json=data)

    def set_template(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update log template"""
        return self.client.post(f'{self.base}/setTemplate/{uuid}', json=data)

    def del_template(self, uuid: str) -> Dict[str, Any]:
        """Delete log template"""
        return self.client.post(f'{self.base}/delTemplate/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get all template settings"""
        return self.client.get(f'{self.base}/get')


class NetflowController:
    """Netflow Controller - Netflow configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/netflow'

    def search_aggregate(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search netflow aggregates"""
        if search_data:
            return self.client.post(f'{self.base}/searchAggregate', json=search_data)
        return self.client.get(f'{self.base}/searchAggregate')

    def get_aggregate(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get netflow aggregate"""
        endpoint = f'{self.base}/getAggregate'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_aggregate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add netflow aggregate"""
        return self.client.post(f'{self.base}/addAggregate', json=data)

    def set_aggregate(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update netflow aggregate"""
        return self.client.post(f'{self.base}/setAggregate/{uuid}', json=data)

    def del_aggregate(self, uuid: str) -> Dict[str, Any]:
        """Delete netflow aggregate"""
        return self.client.post(f'{self.base}/delAggregate/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get netflow settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set netflow settings"""
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure netflow"""
        return self.client.post(f'{self.base}/reconfigure')


class PacketCaptureController:
    """Packet Capture Controller - Packet capture management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/packet_capture'

    def search_job(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search packet capture jobs"""
        if search_data:
            return self.client.post(f'{self.base}/searchJob', json=search_data)
        return self.client.get(f'{self.base}/searchJob')

    def get_job(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get packet capture job"""
        endpoint = f'{self.base}/getJob'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_job(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add packet capture job"""
        return self.client.post(f'{self.base}/addJob', json=data)

    def set_job(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update packet capture job"""
        return self.client.post(f'{self.base}/setJob/{uuid}', json=data)

    def del_job(self, uuid: str) -> Dict[str, Any]:
        """Delete packet capture job"""
        return self.client.post(f'{self.base}/delJob/{uuid}')

    def start(self, uuid: str) -> Dict[str, Any]:
        """Start packet capture"""
        return self.client.post(f'{self.base}/start/{uuid}')

    def stop(self, uuid: str) -> Dict[str, Any]:
        """Stop packet capture"""
        return self.client.post(f'{self.base}/stop/{uuid}')

    def download(self, uuid: str) -> Dict[str, Any]:
        """Download packet capture"""
        return self.client.get(f'{self.base}/download/{uuid}')


class PingController:
    """Ping Controller - ICMP ping utility"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/ping'

    def ping(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform ICMP ping"""
        return self.client.post(f'{self.base}/ping', json=data)


class PortprobeController:
    """Port Probe Controller - Port testing utility"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/portprobe'

    def probe(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Test port connectivity"""
        return self.client.post(f'{self.base}/probe', json=data)


class SystemhealthController:
    """System Health Controller - System health metrics"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/systemhealth'

    def get_rrd_list(self) -> Dict[str, Any]:
        """Get RRD list"""
        return self.client.get(f'{self.base}/getRRDlist')

    def get_system_health(self, database: str) -> Dict[str, Any]:
        """Get system health data"""
        return self.client.get(f'{self.base}/getSystemHealth/{database}')

    def get_interfaces(self) -> Dict[str, Any]:
        """Get interfaces for health monitoring"""
        return self.client.get(f'{self.base}/getInterfaces')

    def get_health_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get health data"""
        return self.client.post(f'{self.base}/getHealthData', json=data)


class TracerouteController:
    """Traceroute Controller - Network trace utility"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/traceroute'

    def traceroute(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform traceroute"""
        return self.client.post(f'{self.base}/traceroute', json=data)


class TrafficController:
    """Traffic Controller - Traffic graph utilities"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'diagnostics/traffic'

    def top(self, interfaces: str) -> Dict[str, Any]:
        """Get top traffic by interface"""
        return self.client.get(f'{self.base}/top/{interfaces}')

    def interface(self, interface: str) -> Dict[str, Any]:
        """Get interface traffic"""
        return self.client.get(f'{self.base}/interface/{interface}')

    def get_interfaces(self) -> Dict[str, Any]:
        """Get interfaces for traffic monitoring"""
        return self.client.get(f'{self.base}/getInterfaces')

    def get_protocols(self) -> Dict[str, Any]:
        """Get protocols"""
        return self.client.get(f'{self.base}/getProtocols')

    def timeseries(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get timeseries traffic data"""
        return self.client.post(f'{self.base}/timeseries', json=data)

    def top_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get top traffic details"""
        return self.client.post(f'{self.base}/top_details', json=data)


class DiagnosticsAPI:
    """Main Diagnostics API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Diagnostics API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.firewall = FirewallController(self.client)
        self.interface = InterfaceController(self.client)
        self.system = SystemController(self.client)
        self.activity = ActivityController(self.client)
        self.network_insight = NetworkInsightController(self.client)
        self.cpu = CpuUsageController(self.client)
        self.dns = DnsController(self.client)
        self.dns_diag = DnsDiagnosticsController(self.client)
        self.lvtemplate = LvtemplateController(self.client)
        self.netflow = NetflowController(self.client)
        self.packet_capture = PacketCaptureController(self.client)
        self.ping = PingController(self.client)
        self.portprobe = PortprobeController(self.client)
        self.systemhealth = SystemhealthController(self.client)
        self.traceroute = TracerouteController(self.client)
        self.traffic = TrafficController(self.client)
