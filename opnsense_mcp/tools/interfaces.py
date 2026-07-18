"""Interface MCP tools for OPNsense"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_interface_tools(mcp, client_manager: ClientManager):
    """Register all interface-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def interface_list_all(details: bool = False) -> Dict[str, Any]:
        """
        List all network interfaces with status.

        Args:
            details: Include detailed information (default: False)

        Returns:
            List of interfaces with name, IP, status, and traffic stats
        """
        return client_manager.interfaces.overview.interfaces_info(details)

    @mcp.tool()
    @handle_sdk_error
    def interface_get_details(identifier: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific interface.

        Args:
            identifier: Interface identifier (e.g., 'wan', 'lan', 'opt1')

        Returns:
            Interface details including IP, gateway, status, traffic stats
        """
        return client_manager.interfaces.overview.get_interface(identifier)

    @mcp.tool()
    @handle_sdk_error
    def interface_reload(identifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Reload/restart a network interface.

        Args:
            identifier: Interface to reload. If omitted, reloads all.

        Returns:
            Reload result
        """
        return client_manager.interfaces.overview.reload_interface(identifier)

    @mcp.tool()
    @handle_sdk_error
    def interface_list_vlans(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all VLAN interfaces.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of VLANs to return

        Returns:
            List of VLAN interfaces with ID, parent, and description
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.interfaces.vlan.search_item(search_data)

    @mcp.tool()
    @handle_sdk_error
    def interface_get_vlan(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific VLAN.

        Args:
            uuid: The UUID of the VLAN

        Returns:
            Complete VLAN configuration
        """
        require_uuid(uuid, "VLAN")
        return client_manager.interfaces.vlan.get_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def interface_add_vlan(
        parent_interface: str,
        vlan_tag: int,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a new VLAN interface.

        Args:
            parent_interface: Parent interface device (e.g., 'igb0', 'em0')
            vlan_tag: VLAN tag/ID (1-4094)
            description: Optional description

        Returns:
            Created VLAN UUID
        """
        vlan_data = {
            "vlan": {
                "if": parent_interface,
                "tag": str(vlan_tag),
                "descr": description or "",
            }
        }
        return client_manager.interfaces.vlan.add_item(vlan_data)

    @mcp.tool()
    @handle_sdk_error
    def interface_delete_vlan(uuid: str) -> Dict[str, Any]:
        """
        Delete a VLAN interface.

        Args:
            uuid: The UUID of the VLAN to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "VLAN")
        return client_manager.interfaces.vlan.del_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def interface_reconfigure_vlans() -> Dict[str, Any]:
        """
        Reconfigure/apply VLAN changes.

        Returns:
            Reconfigure result
        """
        return client_manager.interfaces.vlan.reconfigure()

    @mcp.tool()
    @handle_sdk_error
    def interface_list_vips(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all Virtual IP addresses.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of VIPs to return

        Returns:
            List of VIPs with type, address, and interface
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.interfaces.vip.search_item(search_data)

    @mcp.tool()
    @handle_sdk_error
    def interface_get_vip(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific VIP.

        Args:
            uuid: The UUID of the VIP

        Returns:
            Complete VIP configuration
        """
        require_uuid(uuid, "VIP")
        return client_manager.interfaces.vip.get_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def interface_add_vip(
        interface: str,
        mode: str,
        address: str,
        subnet_bits: int = 32,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a new Virtual IP address.

        Args:
            interface: Interface to assign VIP to (e.g., 'wan', 'lan')
            mode: VIP mode - 'ipalias', 'carp', 'proxyarp', 'other'
            address: IP address for the VIP
            subnet_bits: Subnet mask bits (default: 32)
            description: Optional description

        Returns:
            Created VIP UUID
        """
        vip_data = {
            "vip": {
                "interface": interface,
                "mode": mode,
                "address": address,
                "subnet": str(subnet_bits),
                "descr": description or "",
            }
        }
        return client_manager.interfaces.vip.add_item(vip_data)

    @mcp.tool()
    @handle_sdk_error
    def interface_delete_vip(uuid: str) -> Dict[str, Any]:
        """
        Delete a Virtual IP address.

        Args:
            uuid: The UUID of the VIP to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "VIP")
        return client_manager.interfaces.vip.del_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def interface_reconfigure_vips() -> Dict[str, Any]:
        """
        Reconfigure/apply VIP changes.

        Returns:
            Reconfigure result
        """
        return client_manager.interfaces.vip.reconfigure()

    @mcp.tool()
    @handle_sdk_error
    def interface_list_bridges(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all bridge interfaces.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of bridges to return

        Returns:
            List of bridge interfaces
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.interfaces.bridge.search_item(search_data)

    @mcp.tool()
    @handle_sdk_error
    def interface_add_bridge(
        members: str,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a new bridge interface.

        Args:
            members: Comma-separated list of member interfaces
            description: Optional description

        Returns:
            Created bridge UUID
        """
        bridge_data = {
            "bridge": {
                "members": members,
                "descr": description or "",
            }
        }
        return client_manager.interfaces.bridge.add_item(bridge_data)

    @mcp.tool()
    @handle_sdk_error
    def interface_delete_bridge(uuid: str) -> Dict[str, Any]:
        """
        Delete a bridge interface.

        Args:
            uuid: The UUID of the bridge to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "bridge")
        return client_manager.interfaces.bridge.del_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def interface_reconfigure_bridges() -> Dict[str, Any]:
        """
        Reconfigure/apply bridge changes.

        Returns:
            Reconfigure result
        """
        return client_manager.interfaces.bridge.reconfigure()
