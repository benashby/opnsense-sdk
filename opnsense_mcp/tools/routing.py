"""Routing MCP tools for OPNsense"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_routing_tools(mcp, client_manager: ClientManager):
    """Register all routing-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def routing_list_routes(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all static routes.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of routes to return

        Returns:
            List of static routes with network, gateway, and description
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.routing.routes.search_route(search_data)

    @mcp.tool()
    @handle_sdk_error
    def routing_get_route(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific route.

        Args:
            uuid: The UUID of the route

        Returns:
            Complete route configuration
        """
        require_uuid(uuid, "route")
        return client_manager.routing.routes.get_route(uuid)

    @mcp.tool()
    @handle_sdk_error
    def routing_add_route(
        network: str,
        gateway: str,
        description: Optional[str] = None,
        disabled: bool = False,
    ) -> Dict[str, Any]:
        """
        Create a new static route.

        Args:
            network: Destination network in CIDR notation (e.g., '10.0.0.0/8')
            gateway: Gateway address or gateway group name
            description: Optional route description
            disabled: Whether route is disabled (default: False)

        Returns:
            Created route UUID
        """
        route_data = {
            "route": {
                "network": network,
                "gateway": gateway,
                "disabled": "1" if disabled else "0",
            }
        }
        if description:
            route_data["route"]["descr"] = description

        return client_manager.routing.routes.add_route(route_data)

    @mcp.tool()
    @handle_sdk_error
    def routing_update_route(
        uuid: str,
        network: Optional[str] = None,
        gateway: Optional[str] = None,
        description: Optional[str] = None,
        disabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing static route.

        Args:
            uuid: The UUID of the route to update
            network: New destination network
            gateway: New gateway
            description: New description
            disabled: Whether route is disabled

        Returns:
            Update result
        """
        require_uuid(uuid, "route")
        route_data = {"route": {}}
        if network is not None:
            route_data["route"]["network"] = network
        if gateway is not None:
            route_data["route"]["gateway"] = gateway
        if description is not None:
            route_data["route"]["descr"] = description
        if disabled is not None:
            route_data["route"]["disabled"] = "1" if disabled else "0"

        return client_manager.routing.routes.set_route(uuid, route_data)

    @mcp.tool()
    @handle_sdk_error
    def routing_delete_route(uuid: str) -> Dict[str, Any]:
        """
        Delete a static route.

        Args:
            uuid: The UUID of the route to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "route")
        return client_manager.routing.routes.del_route(uuid)

    @mcp.tool()
    @handle_sdk_error
    def routing_list_gateways(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all gateways.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of gateways to return

        Returns:
            List of gateways with interface, address, and status
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.routing.settings.search_gateway(search_data)

    @mcp.tool()
    @handle_sdk_error
    def routing_get_gateway(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific gateway.

        Args:
            uuid: The UUID of the gateway

        Returns:
            Complete gateway configuration
        """
        require_uuid(uuid, "gateway")
        return client_manager.routing.settings.get_gateway(uuid)

    @mcp.tool()
    @handle_sdk_error
    def routing_add_gateway(
        name: str,
        interface: str,
        gateway: str,
        description: Optional[str] = None,
        default_gw: bool = False,
        monitor_ip: Optional[str] = None,
        disabled: bool = False,
    ) -> Dict[str, Any]:
        """
        Create a new gateway.

        Args:
            name: Gateway name
            interface: Interface for the gateway (e.g., 'wan', 'lan')
            gateway: Gateway IP address
            description: Optional description
            default_gw: Set as default gateway (default: False)
            monitor_ip: IP address to monitor for gateway status
            disabled: Whether gateway is disabled (default: False)

        Returns:
            Created gateway UUID
        """
        gateway_data = {
            "gateway": {
                "name": name,
                "interface": interface,
                "gateway": gateway,
                "disabled": "1" if disabled else "0",
                "defaultgw": "1" if default_gw else "0",
            }
        }
        if description:
            gateway_data["gateway"]["descr"] = description
        if monitor_ip:
            gateway_data["gateway"]["monitor"] = monitor_ip

        return client_manager.routing.settings.add_gateway(gateway_data)

    @mcp.tool()
    @handle_sdk_error
    def routing_delete_gateway(uuid: str) -> Dict[str, Any]:
        """
        Delete a gateway.

        Args:
            uuid: The UUID of the gateway to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "gateway")
        return client_manager.routing.settings.del_gateway(uuid)

    @mcp.tool()
    @handle_sdk_error
    def routing_reconfigure() -> Dict[str, Any]:
        """
        Reconfigure/apply routing changes.

        Call this after modifying routes or gateways for changes to take effect.

        Returns:
            Reconfigure result
        """
        return client_manager.routing.settings.reconfigure()

    @mcp.tool()
    @handle_sdk_error
    def routing_get_settings() -> Dict[str, Any]:
        """
        Get global routing settings.

        Returns:
            Routing configuration settings
        """
        return client_manager.routing.settings.get()
