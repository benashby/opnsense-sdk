"""Diagnostics MCP tools for OPNsense"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error


def register_diagnostics_tools(mcp, client_manager: ClientManager):
    """Register all diagnostics-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def diag_system_info() -> Dict[str, Any]:
        """
        Get system information.

        Returns:
            System details including hostname, version, uptime, and hardware info
        """
        return client_manager.diagnostics.system.system_information()

    @mcp.tool()
    @handle_sdk_error
    def diag_system_resources() -> Dict[str, Any]:
        """
        Get system resource usage.

        Returns:
            CPU, memory, disk usage statistics
        """
        return client_manager.diagnostics.system.system_resources()

    @mcp.tool()
    @handle_sdk_error
    def diag_firewall_states(
        search_phrase: Optional[str] = None,
        limit: int = 100,
    ) -> Dict[str, Any]:
        """
        Query active firewall connection states.

        Args:
            search_phrase: Optional filter text (IP, port, protocol)
            limit: Maximum number of states to return

        Returns:
            Active connection states with source, destination, and protocol
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["filter"] = search_phrase
        return client_manager.diagnostics.firewall.query_states(search_data)

    @mcp.tool()
    @handle_sdk_error
    def diag_firewall_stats() -> Dict[str, Any]:
        """
        Get firewall statistics.

        Returns:
            Packet filter statistics including packet/byte counts
        """
        return client_manager.diagnostics.firewall.pf_statistics()

    @mcp.tool()
    @handle_sdk_error
    def diag_firewall_log(
        limit: int = 50,
        action: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        View firewall log entries.

        Args:
            limit: Maximum number of entries to return
            action: Filter by action ('block', 'pass', 'reject')

        Returns:
            Firewall log entries
        """
        search_data = {"limit": limit}
        if action:
            search_data["action"] = action
        return client_manager.diagnostics.firewall.log(search_data)

    @mcp.tool()
    @handle_sdk_error
    def diag_arp_table() -> Dict[str, Any]:
        """
        Get the ARP table.

        Returns:
            ARP entries with IP, MAC address, and interface
        """
        return client_manager.diagnostics.interface.get_arp()

    @mcp.tool()
    @handle_sdk_error
    def diag_ndp_table() -> Dict[str, Any]:
        """
        Get the NDP (IPv6 Neighbor Discovery) table.

        Returns:
            NDP entries with IPv6 address, MAC, and interface
        """
        return client_manager.diagnostics.interface.get_ndp()

    @mcp.tool()
    @handle_sdk_error
    def diag_routing_table(filter_type: Optional[str] = None) -> Dict[str, Any]:
        """
        View the system routing table.

        Args:
            filter_type: Optional filter - 'inet' for IPv4, 'inet6' for IPv6

        Returns:
            Routing table entries
        """
        return client_manager.diagnostics.interface.get_routes(filter_type)

    @mcp.tool()
    @handle_sdk_error
    def diag_interface_config(identifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Get interface configuration details.

        Args:
            identifier: Optional interface name (e.g., 'wan', 'lan')

        Returns:
            Interface configuration including IP, subnet, gateway
        """
        return client_manager.diagnostics.interface.get_interface_config(identifier)

    @mcp.tool()
    @handle_sdk_error
    def diag_interface_names() -> Dict[str, Any]:
        """
        Get list of interface names and identifiers.

        Returns:
            Mapping of interface identifiers to names
        """
        return client_manager.diagnostics.interface.get_interface_names()

    @mcp.tool()
    @handle_sdk_error
    def diag_flush_arp(ip_address: Optional[str] = None) -> Dict[str, Any]:
        """
        Flush ARP table entries.

        Args:
            ip_address: Specific IP to flush. If omitted, flushes all.

        Returns:
            Flush result
        """
        return client_manager.diagnostics.interface.flush_arp(ip_address)

    @mcp.tool()
    @handle_sdk_error
    def diag_ping(
        host: str,
        count: int = 4,
        source: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Ping a host from the OPNsense firewall.

        Args:
            host: Hostname or IP address to ping
            count: Number of ping requests (default: 4)
            source: Source IP address to use (optional)

        Returns:
            Ping results including RTT and packet loss
        """
        ping_data = {
            "address": host,
            "count": str(count),
        }
        if source:
            ping_data["source"] = source
        return client_manager.diagnostics.ping.ping(ping_data)

    @mcp.tool()
    @handle_sdk_error
    def diag_traceroute(
        host: str,
        source: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Trace route to a host from the OPNsense firewall.

        Args:
            host: Hostname or IP address to trace
            source: Source IP address to use (optional)

        Returns:
            Traceroute results showing each hop
        """
        trace_data = {"address": host}
        if source:
            trace_data["source"] = source
        return client_manager.diagnostics.traceroute.traceroute(trace_data)

    @mcp.tool()
    @handle_sdk_error
    def diag_dns_lookup(hostname: str) -> Dict[str, Any]:
        """
        Perform DNS lookup from the OPNsense firewall.

        Args:
            hostname: Hostname to resolve

        Returns:
            DNS resolution results
        """
        return client_manager.diagnostics.dns.lookup({"hostname": hostname})

    @mcp.tool()
    @handle_sdk_error
    def diag_activity() -> Dict[str, Any]:
        """
        Get system activity and process information.

        Returns:
            Active processes and system load
        """
        return client_manager.diagnostics.activity.get_activity()

    @mcp.tool()
    @handle_sdk_error
    def diag_traffic(interface: str = "wan") -> Dict[str, Any]:
        """
        Get real-time traffic statistics.

        Args:
            interface: Interface to get stats for (default: 'wan')

        Returns:
            Traffic statistics with bytes/packets in/out
        """
        return client_manager.diagnostics.traffic.interface(interface)

    @mcp.tool()
    @handle_sdk_error
    def diag_packet_capture_jobs() -> Dict[str, Any]:
        """
        List packet capture jobs.

        Returns:
            List of configured packet capture jobs
        """
        return client_manager.diagnostics.packet_capture.search_job()
