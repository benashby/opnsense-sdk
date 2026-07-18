"""OpenVPN MCP tools for OPNsense"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_openvpn_tools(mcp, client_manager: ClientManager):
    """Register all OpenVPN-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def openvpn_list_instances(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all OpenVPN instances (servers and clients).

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of instances to return

        Returns:
            List of VPN instances with role, status, and description
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.openvpn.instances.search(search_data)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_get_instance(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific OpenVPN instance.

        Args:
            uuid: The UUID of the instance

        Returns:
            Complete instance configuration
        """
        require_uuid(uuid, "OpenVPN instance")
        return client_manager.openvpn.instances.get(uuid)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_create_instance(
        role: str,
        description: str,
        protocol: str = "udp",
        port: int = 1194,
        dev_mode: str = "tun",
        enabled: bool = True,
    ) -> Dict[str, Any]:
        """
        Create a new OpenVPN instance.

        Args:
            role: Instance role - 'server' or 'client'
            description: Description for the instance
            protocol: Protocol - 'udp', 'tcp', 'udp4', 'udp6', 'tcp4', 'tcp6'
            port: Port number (default: 1194)
            dev_mode: Device mode - 'tun' or 'tap'
            enabled: Whether instance is enabled (default: True)

        Returns:
            Created instance UUID
        """
        instance_data = {
            "instance": {
                "enabled": "1" if enabled else "0",
                "role": role,
                "description": description,
                "proto": protocol,
                "port": str(port),
                "dev_mode": dev_mode,
            }
        }
        return client_manager.openvpn.instances.add(instance_data)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_update_instance(
        uuid: str,
        description: Optional[str] = None,
        protocol: Optional[str] = None,
        port: Optional[int] = None,
        dev_mode: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing OpenVPN instance.

        Args:
            uuid: The UUID of the instance to update
            description: New description
            protocol: New protocol
            port: New port number
            dev_mode: New device mode
            enabled: Whether instance is enabled

        Returns:
            Update result
        """
        require_uuid(uuid, "OpenVPN instance")
        instance_data = {"instance": {}}
        if description is not None:
            instance_data["instance"]["description"] = description
        if protocol is not None:
            instance_data["instance"]["proto"] = protocol
        if port is not None:
            instance_data["instance"]["port"] = str(port)
        if dev_mode is not None:
            instance_data["instance"]["dev_mode"] = dev_mode
        if enabled is not None:
            instance_data["instance"]["enabled"] = "1" if enabled else "0"

        return client_manager.openvpn.instances.set(uuid, instance_data)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_delete_instance(uuid: str) -> Dict[str, Any]:
        """
        Delete an OpenVPN instance.

        Args:
            uuid: The UUID of the instance to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "OpenVPN instance")
        return client_manager.openvpn.instances.delete(uuid)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_toggle_instance(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle an OpenVPN instance enabled/disabled.

        Args:
            uuid: The UUID of the instance
            enabled: Set to True to enable, False to disable. Omit to toggle.

        Returns:
            Toggle result
        """
        require_uuid(uuid, "OpenVPN instance")
        return client_manager.openvpn.instances.toggle(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_list_sessions() -> Dict[str, Any]:
        """
        List active OpenVPN sessions/connections.

        Returns:
            List of connected clients with IP, username, and connection time
        """
        return client_manager.openvpn.service.search_sessions()

    @mcp.tool()
    @handle_sdk_error
    def openvpn_list_routes() -> Dict[str, Any]:
        """
        List OpenVPN routes.

        Returns:
            List of routes pushed by OpenVPN instances
        """
        return client_manager.openvpn.service.search_routes()

    @mcp.tool()
    @handle_sdk_error
    def openvpn_kill_session(common_name: str, server_id: str) -> Dict[str, Any]:
        """
        Kill/disconnect an OpenVPN session.

        Args:
            common_name: The common name (CN) of the client certificate
            server_id: The server instance ID

        Returns:
            Kill result
        """
        return client_manager.openvpn.service.kill_session({
            "common_name": common_name,
            "server_id": server_id,
        })

    @mcp.tool()
    @handle_sdk_error
    def openvpn_start(service_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Start OpenVPN service.

        Args:
            service_id: Optional specific instance ID. If omitted, starts all.

        Returns:
            Start result
        """
        return client_manager.openvpn.service.start_service(service_id)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_stop(service_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Stop OpenVPN service.

        Args:
            service_id: Optional specific instance ID. If omitted, stops all.

        Returns:
            Stop result
        """
        return client_manager.openvpn.service.stop_service(service_id)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_restart(service_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Restart OpenVPN service.

        Args:
            service_id: Optional specific instance ID. If omitted, restarts all.

        Returns:
            Restart result
        """
        return client_manager.openvpn.service.restart_service(service_id)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_reconfigure() -> Dict[str, Any]:
        """
        Reconfigure OpenVPN service.

        Apply configuration changes without full restart.

        Returns:
            Reconfigure result
        """
        return client_manager.openvpn.service.reconfigure()

    @mcp.tool()
    @handle_sdk_error
    def openvpn_export_config(
        vpn_id: str,
        cert_ref: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Export OpenVPN client configuration (.ovpn file).

        Args:
            vpn_id: The VPN instance ID
            cert_ref: Optional certificate reference for the export

        Returns:
            OpenVPN configuration file content
        """
        return client_manager.openvpn.export.download_config(vpn_id, cert_ref)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_get_accounts(vpn_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get VPN accounts available for export.

        Args:
            vpn_id: Optional VPN instance ID to filter by

        Returns:
            List of accounts that can be exported
        """
        return client_manager.openvpn.export.get_accounts(vpn_id)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_list_static_keys(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List OpenVPN static keys.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of keys to return

        Returns:
            List of static keys
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.openvpn.instances.search_static_key(search_data)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_generate_key(key_type: str = "secret") -> Dict[str, Any]:
        """
        Generate a new OpenVPN key.

        Args:
            key_type: Type of key to generate (default: 'secret')

        Returns:
            Generated key data
        """
        return client_manager.openvpn.instances.generate_key(key_type)

    @mcp.tool()
    @handle_sdk_error
    def openvpn_client_package_wizard() -> Dict[str, Any]:
        """
        Interactive wizard to gather all information needed for VPN package generation.

        Returns all available options in one response:
        - OpenVPN instances (servers)
        - User certificates
        - Available IP addresses
        - Configuration preset descriptions

        Use this to see all available options before calling openvpn_generate_client_package.

        Returns:
            Dictionary with instances, certificates, addresses, and preset info
        """
        # Get instances
        instances_result = client_manager.openvpn.instances.search({"rowCount": 100})
        instances = instances_result.get('rows', [])

        # Filter for server instances only
        server_instances = []
        for inst in instances:
            role = inst.get('role', '')
            if 'server' in str(role).lower():
                server_instances.append({
                    'uuid': inst.get('uuid'),
                    'description': inst.get('description', 'N/A'),
                    'enabled': inst.get('enabled'),
                    'protocol': inst.get('proto', 'N/A'),
                    'port': inst.get('local_port', 'N/A')
                })

        # Get user certificates
        certs_result = client_manager.trust.cert.search()
        all_certs = certs_result.get('rows', [])
        user_certs = [
            {
                'uuid': cert.get('uuid'),
                'description': cert.get('descr', 'N/A'),
                'ca': cert.get('caref', 'N/A')
            }
            for cert in all_certs if cert.get('is_user') == '1'
        ]

        # Get available IP addresses
        interfaces_result = client_manager.interfaces.overview.interfaces_info(details=True)
        interfaces = interfaces_result.get('rows', [])

        available_ips = []
        for iface in interfaces:
            iface_id = iface.get('identifier', iface.get('device', 'unknown'))
            iface_desc = iface.get('description', iface.get('device', 'N/A'))
            ipv4_list = iface.get('ipv4', [])

            for ip_entry in ipv4_list:
                addr = ip_entry.get('ipaddr', '')
                if addr:
                    clean_addr = addr.split('/')[0] if '/' in addr else addr
                    # Skip loopback
                    if not clean_addr.startswith('127.'):
                        available_ips.append({
                            'ip': clean_addr,
                            'interface': iface_desc,
                            'interface_id': iface_id
                        })

        # Configuration presets
        presets = {
            "light": {
                "name": "Light (LAN Access Only)",
                "description": "Basic VPN access to server networks only. Your internet traffic stays normal.",
                "features": [
                    "✓ Access to VPN server's local networks",
                    "✓ Your regular internet connection unchanged",
                    "✓ No DNS changes",
                    "Best for: Accessing office resources while keeping normal internet"
                ]
            },
            "standard": {
                "name": "Standard (Recommended)",
                "description": "Balanced security with specific routes and server DNS.",
                "features": [
                    "✓ Access to VPN server's networks",
                    "✓ Use server's DNS for better privacy",
                    "✓ Internet traffic still uses your ISP",
                    "Best for: Most users who want secure LAN access"
                ]
            },
            "heavy": {
                "name": "Heavy (Maximum Security)",
                "description": "ALL traffic and DNS through VPN with leak protection.",
                "features": [
                    "✓ ALL internet traffic routed through VPN",
                    "✓ ALL DNS queries through VPN",
                    "✓ DNS leak protection enabled",
                    "✓ Maximum privacy and security",
                    "Best for: Remote work, untrusted networks, maximum security"
                ]
            }
        }

        return {
            "wizard_info": {
                "step_1": "Select OpenVPN instance",
                "step_2": "Select user certificate",
                "step_3": "Select server IP address",
                "step_4": "Choose configuration preset",
                "step_5": "Call openvpn_generate_client_package() with your choices"
            },
            "instances": server_instances,
            "certificates": user_certs,
            "server_addresses": available_ips,
            "configuration_presets": presets,
            "example_command": {
                "description": "Example of generating a heavy security package",
                "code": "openvpn_generate_client_package(instance_uuid='...', cert_uuid='...', server_address='...', config_preset='heavy')"
            }
        }

    @mcp.tool()
    @handle_sdk_error
    def openvpn_generate_client_package(
        instance_uuid: str,
        cert_uuid: str,
        server_address: str,
        client_name: Optional[str] = None,
        config_preset: str = "standard",
        redirect_gateway: Optional[bool] = None,
        dns_servers: Optional[str] = None,
        block_outside_dns: Optional[bool] = None,
        custom_routes: Optional[str] = None,
        compression: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate a complete OpenVPN client package with advanced configuration options.

        Creates a professional client package with:
        - client.ovpn configuration file with your chosen security/routing settings
        - Separate certificate files (ca.crt, client.crt, client.key, ta.key)
        - README.txt with platform-specific connection instructions

        CONFIGURATION PRESETS:
        - "light": Basic VPN access, no traffic redirection (access server LAN only)
        - "standard": Recommended - VPN for specific routes + use server's DNS (default)
        - "heavy": Maximum security - ALL traffic + DNS through VPN, DNS leak protection

        You can also override specific settings by providing individual parameters.

        WORKFLOW:
        1. List instances: openvpn_list_instances()
        2. List certificates: system_cert_list_user_certs()
        3. List IPs: interface_list_all(details=True)
        4. Generate package with desired preset

        Args:
            instance_uuid: OpenVPN instance UUID (from openvpn_list_instances)
            cert_uuid: Client certificate UUID (from system_cert_list_user_certs)
            server_address: Server IP/hostname (from interface_list_all)
            client_name: Optional friendly name (defaults to certificate name)
            config_preset: "light", "standard", or "heavy" (default: "standard")
            redirect_gateway: Force ALL traffic through VPN (overrides preset)
            dns_servers: Comma-separated DNS IPs like "8.8.8.8,8.8.4.4" (overrides preset)
            block_outside_dns: Block DNS leaks on Windows (overrides preset)
            custom_routes: Comma-separated routes like "10.0.0.0/24,192.168.50.0/24"
            compression: "lzo", "lz4", or None to disable

        Returns:
            Dictionary with 'zip_path' and configuration summary

        Example - Simple (use preset):
            result = openvpn_generate_client_package(
                instance_uuid="b4326f7e-...",
                cert_uuid="e78fdcfe-...",
                server_address="192.168.1.1",
                config_preset="heavy"  # Maximum security
            )

        Example - Custom configuration:
            result = openvpn_generate_client_package(
                instance_uuid="b4326f7e-...",
                cert_uuid="e78fdcfe-...",
                server_address="203.0.113.1",
                client_name="john-work-laptop",
                redirect_gateway=True,
                dns_servers="1.1.1.1,1.0.0.1",  # Cloudflare DNS
                block_outside_dns=True,
                custom_routes="10.50.0.0/16"
            )
        """
        from opnsense_client.ovpn_packager import OVPNPackager

        # Define presets
        presets = {
            "light": {
                "redirect_gateway": False,
                "dns_servers": [],
                "block_outside_dns": False,
                "description": "Basic access - VPN for server networks only"
            },
            "standard": {
                "redirect_gateway": False,
                "dns_servers": [],  # Use server's DNS
                "block_outside_dns": False,
                "description": "Recommended - Specific routes + server DNS"
            },
            "heavy": {
                "redirect_gateway": True,
                "dns_servers": [],  # Use server's DNS
                "block_outside_dns": True,
                "description": "Maximum security - ALL traffic/DNS through VPN"
            }
        }

        # Get preset configuration
        preset_config = presets.get(config_preset.lower(), presets["standard"])

        # Apply overrides (explicit parameters override preset)
        final_redirect_gateway = redirect_gateway if redirect_gateway is not None else preset_config["redirect_gateway"]
        final_block_dns = block_outside_dns if block_outside_dns is not None else preset_config["block_outside_dns"]

        # Parse DNS servers
        final_dns = []
        if dns_servers:
            final_dns = [ip.strip() for ip in dns_servers.split(',')]
        elif preset_config["dns_servers"]:
            final_dns = preset_config["dns_servers"]

        # Parse custom routes
        final_routes = []
        if custom_routes:
            final_routes = [route.strip() for route in custom_routes.split(',')]

        # Generate package with configuration
        packager = OVPNPackager(client_manager.openvpn, client_manager.trust)
        zip_path = packager.create_client_package(
            instance_uuid=instance_uuid,
            cert_uuid=cert_uuid,
            server_address=server_address,
            client_name=client_name,
            redirect_gateway=final_redirect_gateway,
            dns_servers=final_dns if final_dns else None,
            block_outside_dns=final_block_dns,
            custom_routes=final_routes if final_routes else None,
            compression=compression
        )

        # Build configuration summary
        config_summary = {
            "preset": config_preset,
            "redirect_gateway": final_redirect_gateway,
            "dns_servers": final_dns if final_dns else "Use server's DNS",
            "block_outside_dns": final_block_dns,
            "custom_routes": final_routes if final_routes else "None",
            "compression": compression or "Server default"
        }

        return {
            "zip_path": zip_path,
            "configuration": config_summary,
            "message": f"VPN package generated at: {zip_path}\nPreset: {preset_config['description']}"
        }
