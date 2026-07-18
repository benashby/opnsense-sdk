"""Workflow prompts for OPNsense MCP Server"""


def register_workflow_prompts(mcp):
    """Register all workflow-related MCP prompts"""

    @mcp.prompt()
    def firewall_rule() -> str:
        """Step-by-step guide for creating a firewall rule."""
        return """Help me create a firewall rule. Please ask me about:

1. What action should the rule take? (pass/block/reject)
2. Which interface should it apply to? (wan/lan/opt1/etc.)
3. What protocol? (tcp/udp/icmp/any)
4. Source address/network (or 'any')
5. Destination address/network (or 'any')
6. Destination port (if applicable)
7. Should the rule be logged?
8. Description for the rule

After gathering this information, use the firewall_add_rule tool to create
the rule and firewall_apply to activate it."""

    @mcp.prompt()
    def port_forward() -> str:
        """Step-by-step guide for setting up port forwarding."""
        return """Help me set up port forwarding. I need to:

1. Forward external traffic to an internal server
2. Choose the protocol (TCP/UDP/both)
3. Specify the external port(s)
4. Specify the internal server IP
5. Specify the internal port(s)

Please guide me through the process using the firewall DNAT tools
and help me create any necessary firewall rules."""

    @mcp.prompt()
    def vpn_client() -> str:
        """Step-by-step guide for VPN client configuration."""
        return """Help me configure a VPN client. Please help me:

1. Choose between OpenVPN and WireGuard
2. Set up the necessary certificates/keys
3. Configure the connection parameters
4. Export the configuration for the client device
5. Create any firewall rules needed for the VPN

For OpenVPN:
- Use openvpn_create_instance with role='client'
- Use openvpn_export_config to get the .ovpn file

For WireGuard:
- Use wireguard_add_peer to create the peer
- Use wireguard_reconfigure to apply changes"""

    @mcp.prompt()
    def troubleshoot() -> str:
        """Network troubleshooting workflow."""
        return """Help me troubleshoot network connectivity. Please check:

1. Interface status - use interface_list_all to check all interfaces
2. Gateway status - use routing_list_gateways to verify gateways
3. DNS resolution - use diag_dns_lookup to test DNS
4. Network reachability - use diag_ping to test connectivity
5. Routing path - use diag_traceroute if needed
6. Firewall states - use diag_firewall_states to check connections
7. Firewall logs - use diag_firewall_log to check for blocks

Start by gathering system status with diag_system_info."""

    @mcp.prompt()
    def block_country() -> str:
        """Guide for blocking traffic from specific countries."""
        return """Help me block traffic from specific countries. I need to:

1. Create a GeoIP alias with the countries to block
2. Create a firewall rule to block traffic from this alias
3. Apply the changes

Steps:
1. Use firewall_add_alias with type='geoip' and content containing country codes
2. Use firewall_add_rule with action='block' and source_net set to the alias name
3. Use firewall_apply to activate the rule"""

    @mcp.prompt()
    def user_management() -> str:
        """Guide for managing users and API keys."""
        return """Help me manage users on OPNsense. I can help you:

1. List existing users - use auth_list_users
2. Create a new user - use auth_create_user
3. Assign users to groups - use auth_update_user with groups parameter
4. Generate API keys - use auth_generate_api_key
5. Manage groups - use auth_list_groups, auth_create_group

For API access:
1. Create or select a user
2. Assign appropriate groups with required privileges
3. Generate API key (save the secret - it's only shown once!)"""
