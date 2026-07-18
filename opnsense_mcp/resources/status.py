"""Status resources for OPNsense MCP Server"""

from typing import Any, Dict

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error


def register_status_resources(mcp, client_manager: ClientManager):
    """Register all status-related MCP resources"""

    @mcp.resource("opnsense://status/system")
    @handle_sdk_error
    def get_system_status() -> Dict[str, Any]:
        """
        Get OPNsense system status.

        Returns system information including:
        - Hostname and version
        - Uptime
        - CPU and memory usage
        - Disk usage
        """
        system_info = client_manager.diagnostics.system.system_information()
        resources = client_manager.diagnostics.system.system_resources()
        return {
            "system": system_info,
            "resources": resources,
        }

    @mcp.resource("opnsense://status/interfaces")
    @handle_sdk_error
    def get_interface_status() -> Dict[str, Any]:
        """
        Get network interface status.

        Returns status for all interfaces including:
        - IP addresses
        - Link status
        - Traffic statistics
        - Gateway information
        """
        return client_manager.interfaces.overview.interfaces_info(details=True)

    @mcp.resource("opnsense://status/vpn")
    @handle_sdk_error
    def get_vpn_status() -> Dict[str, Any]:
        """
        Get VPN connection status.

        Returns status for:
        - OpenVPN instances and sessions
        - WireGuard tunnels and peers
        """
        openvpn_instances = client_manager.openvpn.instances.search()
        openvpn_sessions = client_manager.openvpn.service.search_sessions()
        wireguard_status = client_manager.wireguard.service.show()

        return {
            "openvpn": {
                "instances": openvpn_instances,
                "sessions": openvpn_sessions,
            },
            "wireguard": wireguard_status,
        }

    @mcp.resource("opnsense://status/firewall")
    @handle_sdk_error
    def get_firewall_status() -> Dict[str, Any]:
        """
        Get firewall status.

        Returns:
        - Rule statistics
        - Active states count
        - PF statistics
        """
        rule_stats = client_manager.firewall.filter_util.rule_stats()
        pf_stats = client_manager.diagnostics.firewall.pf_statistics()

        return {
            "rules": rule_stats,
            "pf_statistics": pf_stats,
        }

    @mcp.resource("opnsense://docs/firewall")
    def get_firewall_docs() -> str:
        """
        Get documentation for firewall tools.
        """
        return """# OPNsense Firewall Tools

## Available Tools

### Rule Management
- `firewall_list_rules` - List all firewall rules
- `firewall_get_rule` - Get details of a specific rule
- `firewall_add_rule` - Create a new firewall rule
- `firewall_update_rule` - Update an existing rule
- `firewall_delete_rule` - Delete a rule
- `firewall_toggle_rule` - Enable/disable a rule
- `firewall_apply` - Apply pending changes

### Alias Management
- `firewall_list_aliases` - List all aliases
- `firewall_get_alias` - Get alias details
- `firewall_add_alias` - Create a new alias
- `firewall_update_alias` - Update an alias
- `firewall_delete_alias` - Delete an alias

### Quick Actions
- `firewall_quick_block_ip` - Quickly block an IP address
- `firewall_savepoint` - Create a configuration checkpoint
- `firewall_revert` - Revert to previous configuration

## Common Workflows

### Block an IP Address
1. Use `firewall_quick_block_ip` with the IP address
2. Changes are automatically applied

### Create a Port Allow Rule
1. Use `firewall_add_rule` with:
   - action: "pass"
   - interface: "wan"
   - protocol: "tcp"
   - destination_port: "443"
2. Call `firewall_apply` to activate
"""

    @mcp.resource("opnsense://docs/vpn")
    def get_vpn_docs() -> str:
        """
        Get documentation for VPN tools.
        """
        return """# OPNsense VPN Tools

## OpenVPN

### Instance Management
- `openvpn_list_instances` - List all VPN instances
- `openvpn_get_instance` - Get instance details
- `openvpn_create_instance` - Create new server/client
- `openvpn_toggle_instance` - Enable/disable instance

### Session Management
- `openvpn_list_sessions` - View active connections
- `openvpn_kill_session` - Disconnect a client

### Service Control
- `openvpn_start` - Start VPN service
- `openvpn_stop` - Stop VPN service
- `openvpn_restart` - Restart VPN service

### Configuration Export
- `openvpn_export_config` - Export .ovpn file

## WireGuard

### Server Management
- `wireguard_list_servers` - List WireGuard interfaces
- `wireguard_add_server` - Create new server
- `wireguard_toggle_server` - Enable/disable server

### Peer Management
- `wireguard_list_peers` - List all peers
- `wireguard_add_peer` - Add new peer
- `wireguard_delete_peer` - Remove peer

### Service Control
- `wireguard_status` - Get service status
- `wireguard_restart` - Restart service
"""
