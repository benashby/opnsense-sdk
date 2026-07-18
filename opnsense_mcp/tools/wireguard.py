"""WireGuard MCP tools for OPNsense"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_wireguard_tools(mcp, client_manager: ClientManager):
    """Register all WireGuard-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def wireguard_list_servers(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all WireGuard server interfaces.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of servers to return

        Returns:
            List of WireGuard servers with name, port, and status
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.wireguard.server.search_server(search_data)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_get_server(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a WireGuard server.

        Args:
            uuid: The UUID of the server

        Returns:
            Complete server configuration including keys and peers
        """
        require_uuid(uuid, "WireGuard server")
        return client_manager.wireguard.server.get_server(uuid)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_add_server(
        name: str,
        listen_port: int,
        tunnel_address: str,
        private_key: Optional[str] = None,
        public_key: Optional[str] = None,
        dns_servers: Optional[str] = None,
        enabled: bool = True,
    ) -> Dict[str, Any]:
        """
        Create a new WireGuard server interface.

        Args:
            name: Server name/description
            listen_port: UDP port to listen on
            tunnel_address: Tunnel IP address (e.g., '10.0.0.1/24')
            private_key: Server private key (generated if not provided)
            public_key: Server public key (derived from private key)
            dns_servers: DNS servers to push to clients
            enabled: Whether server is enabled (default: True)

        Returns:
            Created server UUID
        """
        server_data = {
            "server": {
                "enabled": "1" if enabled else "0",
                "name": name,
                "port": str(listen_port),
                "tunneladdress": tunnel_address,
            }
        }
        if private_key:
            server_data["server"]["privkey"] = private_key
        if public_key:
            server_data["server"]["pubkey"] = public_key
        if dns_servers:
            server_data["server"]["dns"] = dns_servers

        return client_manager.wireguard.server.add_server(server_data)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_update_server(
        uuid: str,
        name: Optional[str] = None,
        listen_port: Optional[int] = None,
        tunnel_address: Optional[str] = None,
        dns_servers: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update a WireGuard server.

        Args:
            uuid: The UUID of the server to update
            name: New server name
            listen_port: New listen port
            tunnel_address: New tunnel address
            dns_servers: New DNS servers
            enabled: Whether server is enabled

        Returns:
            Update result
        """
        require_uuid(uuid, "WireGuard server")
        server_data = {"server": {}}
        if name is not None:
            server_data["server"]["name"] = name
        if listen_port is not None:
            server_data["server"]["port"] = str(listen_port)
        if tunnel_address is not None:
            server_data["server"]["tunneladdress"] = tunnel_address
        if dns_servers is not None:
            server_data["server"]["dns"] = dns_servers
        if enabled is not None:
            server_data["server"]["enabled"] = "1" if enabled else "0"

        return client_manager.wireguard.server.set_server(uuid, server_data)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_delete_server(uuid: str) -> Dict[str, Any]:
        """
        Delete a WireGuard server.

        Args:
            uuid: The UUID of the server to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "WireGuard server")
        return client_manager.wireguard.server.del_server(uuid)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_toggle_server(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle a WireGuard server enabled/disabled.

        Args:
            uuid: The UUID of the server
            enabled: Set to True to enable, False to disable. Omit to toggle.

        Returns:
            Toggle result
        """
        require_uuid(uuid, "WireGuard server")
        return client_manager.wireguard.server.toggle_server(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_list_peers(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all WireGuard peers/clients.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of peers to return

        Returns:
            List of peers with name, public key, and allowed IPs
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.wireguard.client_ctrl.search_client(search_data)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_get_peer(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a WireGuard peer.

        Args:
            uuid: The UUID of the peer

        Returns:
            Complete peer configuration
        """
        require_uuid(uuid, "WireGuard peer")
        return client_manager.wireguard.client_ctrl.get_client(uuid)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_add_peer(
        name: str,
        public_key: str,
        tunnel_address: str,
        server_address: Optional[str] = None,
        server_port: Optional[int] = None,
        preshared_key: Optional[str] = None,
        keepalive: Optional[int] = None,
        enabled: bool = True,
    ) -> Dict[str, Any]:
        """
        Create a new WireGuard peer/client.

        Args:
            name: Peer name/description
            public_key: Peer's public key
            tunnel_address: Allowed IPs for the peer (e.g., '10.0.0.2/32')
            server_address: Server endpoint for road warrior clients
            server_port: Server port for road warrior clients
            preshared_key: Optional preshared key for extra security
            keepalive: Persistent keepalive interval in seconds
            enabled: Whether peer is enabled (default: True)

        Returns:
            Created peer UUID
        """
        peer_data = {
            "client": {
                "enabled": "1" if enabled else "0",
                "name": name,
                "pubkey": public_key,
                "tunneladdress": tunnel_address,
            }
        }
        if server_address:
            peer_data["client"]["serveraddress"] = server_address
        if server_port:
            peer_data["client"]["serverport"] = str(server_port)
        if preshared_key:
            peer_data["client"]["psk"] = preshared_key
        if keepalive is not None:
            peer_data["client"]["keepalive"] = str(keepalive)

        return client_manager.wireguard.client_ctrl.add_client(peer_data)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_delete_peer(uuid: str) -> Dict[str, Any]:
        """
        Delete a WireGuard peer.

        Args:
            uuid: The UUID of the peer to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "WireGuard peer")
        return client_manager.wireguard.client_ctrl.del_client(uuid)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_toggle_peer(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle a WireGuard peer enabled/disabled.

        Args:
            uuid: The UUID of the peer
            enabled: Set to True to enable, False to disable. Omit to toggle.

        Returns:
            Toggle result
        """
        require_uuid(uuid, "WireGuard peer")
        return client_manager.wireguard.client_ctrl.toggle_client(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def wireguard_status() -> Dict[str, Any]:
        """
        Get WireGuard service status and connection info.

        Returns:
            Service status including active tunnels and handshakes
        """
        return client_manager.wireguard.service.show()

    @mcp.tool()
    @handle_sdk_error
    def wireguard_restart() -> Dict[str, Any]:
        """
        Restart the WireGuard service.

        Returns:
            Restart result
        """
        return client_manager.wireguard.service.restart()

    @mcp.tool()
    @handle_sdk_error
    def wireguard_reconfigure() -> Dict[str, Any]:
        """
        Reconfigure WireGuard service.

        Apply configuration changes without full restart.

        Returns:
            Reconfigure result
        """
        return client_manager.wireguard.service.reconfigure()
