"""Firewall MCP tools for OPNsense"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_firewall_tools(mcp, client_manager: ClientManager):
    """Register all firewall-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def firewall_list_rules(
        search_phrase: Optional[str] = None,
        interface: Optional[str] = None,
        category: Optional[str] = None,
        show_all: bool = False,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List firewall rules with optional filtering.

        Args:
            search_phrase: Optional text to search for in rules
            interface: Filter by interface name (e.g., 'wan', 'lan')
            category: Filter by category UUID
            show_all: Show all rules without pagination (default: False)
            limit: Maximum number of rules to return (default 50)

        Returns:
            List of firewall rules with UUID, description, and status

        Note:
            OPNsense interface filtering quirk: single interface works correctly,
            but multiple interfaces returns all rules. Call multiple times for
            multi-interface filtering.
        """
        # Build search_data for search_phrase if provided
        search_data = None
        if search_phrase:
            search_data = {"searchPhrase": search_phrase}
            if not show_all:
                search_data["rowCount"] = limit

        # Use SDK explicit parameters (exercises new functionality)
        if search_data:
            # Use legacy dict style when search_phrase is provided
            return client_manager.firewall.filter.search_rule(search_data)
        else:
            # Use new explicit parameters
            return client_manager.firewall.filter.search_rule(
                interface=interface,
                category=category,
                show_all=show_all,
                row_count=limit,
                current_page=0,
            )

    @mcp.tool()
    @handle_sdk_error
    def firewall_get_rule(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific firewall rule.

        Args:
            uuid: The UUID of the firewall rule

        Returns:
            Complete rule configuration including action, source, destination, ports
        """
        require_uuid(uuid, "firewall rule")
        return client_manager.firewall.filter.get_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_add_rule(
        action: str,
        interface: str,
        direction: str = "in",
        protocol: Optional[str] = None,
        source_net: str = "any",
        source_port: Optional[str] = None,
        destination_net: str = "any",
        destination_port: Optional[str] = None,
        description: Optional[str] = None,
        enabled: bool = True,
        log: bool = False,
        ipprotocol: str = "inet",
    ) -> Dict[str, Any]:
        """
        Create a new firewall rule.

        Args:
            action: Rule action - 'pass', 'block', or 'reject'
            interface: Interface name (e.g., 'wan', 'lan', 'opt1')
            direction: Traffic direction - 'in' or 'out' (default: 'in')
            protocol: Protocol - 'tcp', 'udp', 'icmp', or None for any
            source_net: Source network (default: 'any')
            source_port: Source port or range (optional)
            destination_net: Destination network (default: 'any')
            destination_port: Destination port or range (optional)
            description: Rule description (optional)
            enabled: Whether rule is enabled (default: True)
            log: Enable logging (default: False)
            ipprotocol: IP version - 'inet', 'inet6', or 'inet46' (default: 'inet')

        Returns:
            Created rule UUID and status
        """
        rule_data = {
            "rule": {
                "enabled": "1" if enabled else "0",
                "action": action,
                "interface": interface,
                "direction": direction,
                "ipprotocol": ipprotocol,
                "log": "1" if log else "0",
                "source_net": source_net,
                "destination_net": destination_net,
            }
        }
        if protocol:
            rule_data["rule"]["protocol"] = protocol
        if source_port:
            rule_data["rule"]["source_port"] = source_port
        if destination_port:
            rule_data["rule"]["destination_port"] = destination_port
        if description:
            rule_data["rule"]["description"] = description

        return client_manager.firewall.filter.add_rule(rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_update_rule(
        uuid: str,
        action: Optional[str] = None,
        interface: Optional[str] = None,
        direction: Optional[str] = None,
        protocol: Optional[str] = None,
        source_net: Optional[str] = None,
        source_port: Optional[str] = None,
        destination_net: Optional[str] = None,
        destination_port: Optional[str] = None,
        description: Optional[str] = None,
        enabled: Optional[bool] = None,
        log: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing firewall rule.

        Args:
            uuid: The UUID of the rule to update
            action: Rule action - 'pass', 'block', or 'reject'
            interface: Interface name
            direction: Traffic direction - 'in' or 'out'
            protocol: Protocol
            source_net: Source network
            source_port: Source port
            destination_net: Destination network
            destination_port: Destination port
            description: Rule description
            enabled: Whether rule is enabled
            log: Enable logging

        Returns:
            Update result
        """
        require_uuid(uuid, "firewall rule")
        rule_data = {"rule": {}}
        if action is not None:
            rule_data["rule"]["action"] = action
        if interface is not None:
            rule_data["rule"]["interface"] = interface
        if direction is not None:
            rule_data["rule"]["direction"] = direction
        if protocol is not None:
            rule_data["rule"]["protocol"] = protocol
        if source_net is not None:
            rule_data["rule"]["source_net"] = source_net
        if source_port is not None:
            rule_data["rule"]["source_port"] = source_port
        if destination_net is not None:
            rule_data["rule"]["destination_net"] = destination_net
        if destination_port is not None:
            rule_data["rule"]["destination_port"] = destination_port
        if description is not None:
            rule_data["rule"]["description"] = description
        if enabled is not None:
            rule_data["rule"]["enabled"] = "1" if enabled else "0"
        if log is not None:
            rule_data["rule"]["log"] = "1" if log else "0"

        return client_manager.firewall.filter.set_rule(uuid, rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_delete_rule(uuid: str) -> Dict[str, Any]:
        """
        Delete a firewall rule.

        Args:
            uuid: The UUID of the rule to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "firewall rule")
        return client_manager.firewall.filter.del_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_delete_rules_bulk(uuids: list[str]) -> Dict[str, Any]:
        """
        Delete multiple firewall rules in a single operation.

        This tool validates all UUIDs first, attempts to delete all rules
        (continuing on individual failures), and applies firewall changes
        once at the end if any deletions succeeded.

        Args:
            uuids: List of firewall rule UUIDs to delete

        Returns:
            Detailed results with per-rule status and summary statistics:
            - total: Total number of UUIDs provided
            - succeeded: Number of successful deletions
            - failed: Number of failed deletions
            - results: List of per-rule results with uuid, success, and message
            - apply_result: Result of firewall apply operation (if any succeeded)
        """
        if not uuids:
            return {
                "total": 0,
                "succeeded": 0,
                "failed": 0,
                "results": [],
                "message": "No UUIDs provided"
            }

        # Validate all UUIDs before starting
        for uuid in uuids:
            require_uuid(uuid, "firewall rule")

        # Delete and collect results
        results = []
        succeeded = 0
        failed = 0

        for uuid in uuids:
            try:
                result = client_manager.firewall.filter.del_rule(uuid)
                if result.get('result') == 'deleted':
                    results.append({
                        "uuid": uuid,
                        "success": True,
                        "message": "Successfully deleted"
                    })
                    succeeded += 1
                else:
                    results.append({
                        "uuid": uuid,
                        "success": False,
                        "message": f"Unexpected response: {result}"
                    })
                    failed += 1
            except Exception as e:
                results.append({
                    "uuid": uuid,
                    "success": False,
                    "message": str(e)
                })
                failed += 1

        # Apply firewall changes if any succeeded
        apply_result = None
        if succeeded > 0:
            try:
                apply_result = client_manager.firewall.filter.apply()
            except Exception as e:
                apply_result = {"status": "error", "message": str(e)}

        return {
            "total": len(uuids),
            "succeeded": succeeded,
            "failed": failed,
            "results": results,
            "apply_result": apply_result
        }

    @mcp.tool()
    @handle_sdk_error
    def firewall_toggle_rule(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle a firewall rule enabled/disabled.

        Args:
            uuid: The UUID of the rule
            enabled: Set to True to enable, False to disable. Omit to toggle.

        Returns:
            Toggle result
        """
        require_uuid(uuid, "firewall rule")
        return client_manager.firewall.filter.toggle_rule(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def firewall_apply() -> Dict[str, Any]:
        """
        Apply pending firewall changes.

        This must be called after adding, updating, or deleting rules
        for changes to take effect.

        Returns:
            Apply result
        """
        return client_manager.firewall.filter.apply()

    @mcp.tool()
    @handle_sdk_error
    def firewall_savepoint() -> Dict[str, Any]:
        """
        Create a firewall configuration savepoint.

        Use this before making changes to enable rollback if needed.

        Returns:
            Savepoint identifier
        """
        return client_manager.firewall.filter.savepoint()

    @mcp.tool()
    @handle_sdk_error
    def firewall_revert() -> Dict[str, Any]:
        """
        Revert to the previous firewall configuration.

        This undoes changes made since the last apply.

        Returns:
            Revert result
        """
        return client_manager.firewall.filter.revert()

    @mcp.tool()
    @handle_sdk_error
    def firewall_list_aliases(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List firewall aliases (IP/port groups).

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of aliases to return

        Returns:
            List of aliases with name, type, and content
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.firewall.alias.search_item(search_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_get_alias(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific alias.

        Args:
            uuid: The UUID of the alias

        Returns:
            Complete alias configuration
        """
        require_uuid(uuid, "alias")
        return client_manager.firewall.alias.get_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_add_alias(
        name: str,
        alias_type: str,
        content: str,
        description: Optional[str] = None,
        enabled: bool = True,
    ) -> Dict[str, Any]:
        """
        Create a new firewall alias.

        Args:
            name: Alias name (alphanumeric, must start with letter)
            alias_type: Type - 'host', 'network', 'port', 'url', 'geoip'
            content: Alias content (IPs, networks, or ports separated by newlines)
            description: Optional description
            enabled: Whether alias is enabled (default: True)

        Returns:
            Created alias UUID
        """
        alias_data = {
            "alias": {
                "enabled": "1" if enabled else "0",
                "name": name,
                "type": alias_type,
                "content": content,
                "description": description or "",
            }
        }
        return client_manager.firewall.alias.add_item(alias_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_update_alias(
        uuid: str,
        name: Optional[str] = None,
        alias_type: Optional[str] = None,
        content: Optional[str] = None,
        description: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing alias.

        Args:
            uuid: The UUID of the alias to update
            name: New alias name
            alias_type: New type
            content: New content
            description: New description
            enabled: Whether alias is enabled

        Returns:
            Update result
        """
        require_uuid(uuid, "alias")
        alias_data = {"alias": {}}
        if name is not None:
            alias_data["alias"]["name"] = name
        if alias_type is not None:
            alias_data["alias"]["type"] = alias_type
        if content is not None:
            alias_data["alias"]["content"] = content
        if description is not None:
            alias_data["alias"]["description"] = description
        if enabled is not None:
            alias_data["alias"]["enabled"] = "1" if enabled else "0"

        return client_manager.firewall.alias.set_item(uuid, alias_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_delete_alias(uuid: str) -> Dict[str, Any]:
        """
        Delete a firewall alias.

        Args:
            uuid: The UUID of the alias to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "alias")
        return client_manager.firewall.alias.del_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_get_alias_uuid(name: str) -> Dict[str, Any]:
        """
        Get the UUID of an alias by its name.

        Args:
            name: The alias name

        Returns:
            Alias UUID
        """
        return client_manager.firewall.alias.get_alias_uuid(name)

    @mcp.tool()
    @handle_sdk_error
    def firewall_list_alias_content(alias_name: str) -> Dict[str, Any]:
        """
        List the runtime content of an alias.

        This shows the resolved IP addresses/ports currently in the alias table.

        Args:
            alias_name: The alias name

        Returns:
            List of entries in the alias
        """
        return client_manager.firewall.alias_util.list(alias_name)

    @mcp.tool()
    @handle_sdk_error
    def firewall_reconfigure_aliases() -> Dict[str, Any]:
        """
        Reconfigure/reload all aliases.

        Call this after modifying aliases for changes to take effect.

        Returns:
            Reconfigure result
        """
        return client_manager.firewall.alias.reconfigure()

    @mcp.tool()
    @handle_sdk_error
    def firewall_quick_block_ip(
        ip_address: str,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Quickly block an IP address on all interfaces.

        This is a composite operation that:
        1. Creates a block rule for the IP on WAN
        2. Applies the firewall changes

        Args:
            ip_address: The IP address to block
            description: Optional description for the rule

        Returns:
            Result with created rule UUID
        """
        rule_data = {
            "rule": {
                "enabled": "1",
                "action": "block",
                "interface": "wan",
                "direction": "in",
                "ipprotocol": "inet",
                "source_net": ip_address,
                "destination_net": "any",
                "log": "1",
                "description": description or f"Block {ip_address}",
            }
        }
        result = client_manager.firewall.filter.add_rule(rule_data)
        if result.get("uuid"):
            client_manager.firewall.filter.apply()
        return result

    @mcp.tool()
    @handle_sdk_error
    def firewall_get_rule_stats() -> Dict[str, Any]:
        """
        Get traffic statistics for all firewall rules.

        Returns:
            Rule statistics including packet and byte counts
        """
        return client_manager.firewall.filter_util.rule_stats()

    @mcp.tool()
    @handle_sdk_error
    def firewall_list_interfaces() -> Dict[str, Any]:
        """
        Get list of interfaces available for firewall rules.

        Returns:
            List of interface names and identifiers
        """
        return client_manager.firewall.filter.get_interface_list()

    @mcp.tool()
    @handle_sdk_error
    def firewall_list_categories() -> Dict[str, Any]:
        """
        List firewall rule categories.

        Returns:
            List of available categories
        """
        return client_manager.firewall.filter.list_categories()

    @mcp.tool()
    @handle_sdk_error
    def firewall_move_rule(rule_uuid: str, before_uuid: str) -> Dict[str, Any]:
        """
        Move a firewall rule before another rule.

        Args:
            rule_uuid: UUID of the rule to move
            before_uuid: UUID of the rule to move before

        Returns:
            Move result
        """
        require_uuid(rule_uuid, "rule to move")
        require_uuid(before_uuid, "target rule")
        return client_manager.firewall.filter.move_rule_before(rule_uuid, before_uuid)
