"""MCP Tools for OPNsense API operations"""

from .firewall import register_firewall_tools
from .firewall_nat import register_firewall_nat_tools
from .firewall_organization import register_firewall_organization_tools
from .firewall_advanced import register_firewall_advanced_tools
from .auth import register_auth_tools
from .openvpn import register_openvpn_tools
from .interfaces import register_interface_tools
from .wireguard import register_wireguard_tools
from .routing import register_routing_tools
from .diagnostics import register_diagnostics_tools
from .system import register_system_tools


def register_all_tools(mcp, client_manager):
    """Register all MCP tools with the server"""
    register_firewall_tools(mcp, client_manager)
    register_firewall_nat_tools(mcp, client_manager)
    register_firewall_organization_tools(mcp, client_manager)
    register_firewall_advanced_tools(mcp, client_manager)
    register_auth_tools(mcp, client_manager)
    register_openvpn_tools(mcp, client_manager)
    register_interface_tools(mcp, client_manager)
    register_wireguard_tools(mcp, client_manager)
    register_routing_tools(mcp, client_manager)
    register_diagnostics_tools(mcp, client_manager)
    register_system_tools(mcp, client_manager)


__all__ = [
    "register_all_tools",
    "register_firewall_tools",
    "register_firewall_nat_tools",
    "register_firewall_organization_tools",
    "register_firewall_advanced_tools",
    "register_auth_tools",
    "register_openvpn_tools",
    "register_interface_tools",
    "register_wireguard_tools",
    "register_routing_tools",
    "register_diagnostics_tools",
    "register_system_tools",
]
