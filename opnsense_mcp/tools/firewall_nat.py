"""Firewall NAT MCP tools for OPNsense

Provides complete NAT management including:
- Port forwarding (DNAT)
- Outbound NAT (SNAT)
- 1:1 NAT
- IPv6 NPT (Network Prefix Translation)
"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_firewall_nat_tools(mcp, client_manager: ClientManager):
    """Register all NAT-related MCP tools"""

    # ========== Port Forwarding (DNAT) Tools ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_list_rules(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List port forwarding (destination NAT) rules.

        Port forwarding redirects incoming traffic on specific ports to internal
        IP addresses, commonly used to expose services behind NAT.

        Args:
            search_phrase: Optional text to search for in rules
            limit: Maximum number of rules to return (default 50)

        Returns:
            List of DNAT rules with UUID, interface, ports, and targets

        Example:
            List all port forwarding rules:
            ```python
            rules = firewall_dnat_list_rules()
            ```

            Search for HTTPS forwards:
            ```python
            https_rules = firewall_dnat_list_rules(search_phrase='443')
            ```
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.firewall.dnat.search_rule(search_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_get_rule(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific port forwarding rule.

        Args:
            uuid: The UUID of the DNAT rule

        Returns:
            Complete rule configuration including interface, protocol, ports, and target

        Example:
            ```python
            rule = firewall_dnat_get_rule('a1b2c3d4-...')
            print(f"Forwarding to: {rule['rule']['target']}")
            ```
        """
        require_uuid(uuid, "DNAT rule")
        return client_manager.firewall.dnat.get_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_add_rule(
        interface: str,
        protocol: str,
        destination_port: str,
        redirect_target_ip: str,
        redirect_target_port: Optional[str] = None,
        source_net: str = "any",
        destination_net: Optional[str] = None,
        description: Optional[str] = None,
        enabled: bool = True,
        log: bool = False,
        nat_reflection: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a port forwarding (destination NAT) rule.

        Port forwarding redirects incoming traffic to an internal IP address,
        commonly used to expose services behind NAT (e.g., web servers, game
        servers, remote desktop).

        Args:
            interface: Interface to forward on (e.g., 'wan', 'opt1')
            protocol: Protocol - 'tcp', 'udp', or 'tcp/udp'
            destination_port: External port to forward (e.g., '80', '443', '8080-8090')
            redirect_target_ip: Internal IP to forward to (e.g., '192.168.1.100')
            redirect_target_port: Internal port (optional, defaults to destination_port)
            source_net: Source network filter (default: 'any')
            destination_net: Destination IP (default: interface IP)
            description: Rule description (optional)
            enabled: Enable rule immediately (default: True)
            log: Enable logging (default: False)
            nat_reflection: NAT reflection mode - 'enable', 'purenat', 'disable'

        Returns:
            Created rule UUID and status. Call firewall_apply() to activate changes.

        Example:
            Forward external HTTPS to internal web server:
            ```python
            result = firewall_dnat_add_rule(
                interface='wan',
                protocol='tcp',
                destination_port='443',
                redirect_target_ip='192.168.1.10',
                description='Internal web server HTTPS'
            )
            firewall_apply()
            ```

            Port translation (external 8080 to internal 80):
            ```python
            result = firewall_dnat_add_rule(
                interface='wan',
                protocol='tcp',
                destination_port='8080',
                redirect_target_ip='192.168.1.20',
                redirect_target_port='80',
                description='Web app on custom port'
            )
            firewall_apply()
            ```
        """
        rule_data = {
            "rule": {
                "enabled": "1" if enabled else "0",
                "interface": interface,
                "protocol": protocol,
                "destination_port": destination_port,
                "target": redirect_target_ip,
                "source_net": source_net,
                "log": "1" if log else "0",
            }
        }

        # Optional redirect port (defaults to destination_port if not specified)
        if redirect_target_port:
            rule_data["rule"]["local-port"] = redirect_target_port

        # Optional destination network (defaults to interface IP)
        if destination_net:
            rule_data["rule"]["destination_net"] = destination_net

        if description:
            rule_data["rule"]["description"] = description

        if nat_reflection:
            rule_data["rule"]["natreflection"] = nat_reflection

        return client_manager.firewall.dnat.add_rule(rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_update_rule(
        uuid: str,
        interface: Optional[str] = None,
        protocol: Optional[str] = None,
        destination_port: Optional[str] = None,
        redirect_target_ip: Optional[str] = None,
        redirect_target_port: Optional[str] = None,
        source_net: Optional[str] = None,
        destination_net: Optional[str] = None,
        description: Optional[str] = None,
        enabled: Optional[bool] = None,
        log: Optional[bool] = None,
        nat_reflection: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing port forwarding rule.

        Only provided parameters will be updated. Omitted parameters remain unchanged.

        Args:
            uuid: The UUID of the rule to update
            interface: Interface to forward on
            protocol: Protocol - 'tcp', 'udp', or 'tcp/udp'
            destination_port: External port
            redirect_target_ip: Internal IP
            redirect_target_port: Internal port
            source_net: Source network filter
            destination_net: Destination IP
            description: Rule description
            enabled: Whether rule is enabled
            log: Enable logging
            nat_reflection: NAT reflection mode

        Returns:
            Update result. Call firewall_apply() to activate changes.

        Example:
            Enable logging on an existing rule:
            ```python
            firewall_dnat_update_rule(uuid='a1b2c3d4-...', log=True)
            firewall_apply()
            ```

            Change target IP:
            ```python
            firewall_dnat_update_rule(
                uuid='a1b2c3d4-...',
                redirect_target_ip='192.168.1.50'
            )
            firewall_apply()
            ```
        """
        require_uuid(uuid, "DNAT rule")
        rule_data = {"rule": {}}

        if interface is not None:
            rule_data["rule"]["interface"] = interface
        if protocol is not None:
            rule_data["rule"]["protocol"] = protocol
        if destination_port is not None:
            rule_data["rule"]["destination_port"] = destination_port
        if redirect_target_ip is not None:
            rule_data["rule"]["target"] = redirect_target_ip
        if redirect_target_port is not None:
            rule_data["rule"]["local-port"] = redirect_target_port
        if source_net is not None:
            rule_data["rule"]["source_net"] = source_net
        if destination_net is not None:
            rule_data["rule"]["destination_net"] = destination_net
        if description is not None:
            rule_data["rule"]["description"] = description
        if enabled is not None:
            rule_data["rule"]["enabled"] = "1" if enabled else "0"
        if log is not None:
            rule_data["rule"]["log"] = "1" if log else "0"
        if nat_reflection is not None:
            rule_data["rule"]["natreflection"] = nat_reflection

        return client_manager.firewall.dnat.set_rule(uuid, rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_delete_rule(uuid: str) -> Dict[str, Any]:
        """
        Delete a port forwarding rule.

        Args:
            uuid: The UUID of the rule to delete

        Returns:
            Deletion result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_dnat_delete_rule('a1b2c3d4-...')
            firewall_apply()
            ```
        """
        require_uuid(uuid, "DNAT rule")
        return client_manager.firewall.dnat.del_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_toggle_rule(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle a port forwarding rule enabled/disabled.

        Args:
            uuid: The UUID of the rule
            enabled: Set to True to enable, False to disable. Omit to toggle current state.

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            Disable a rule temporarily:
            ```python
            firewall_dnat_toggle_rule('a1b2c3d4-...', enabled=False)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "DNAT rule")
        if enabled is not None:
            # SDK expects "disabled" parameter (inverted logic)
            disabled = not enabled
            return client_manager.firewall.dnat.toggle_rule(uuid, disabled)
        return client_manager.firewall.dnat.toggle_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_toggle_log(uuid: str, log: bool) -> Dict[str, Any]:
        """
        Toggle logging for a specific port forwarding rule.

        Args:
            uuid: The UUID of the rule
            log: True to enable logging, False to disable

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_dnat_toggle_log('a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "DNAT rule")
        return client_manager.firewall.dnat.toggle_rule_log(uuid, int(log))

    @mcp.tool()
    @handle_sdk_error
    def firewall_dnat_move_rule(rule_uuid: str, before_uuid: str) -> Dict[str, Any]:
        """
        Move a port forwarding rule before another rule.

        Rule order matters for NAT processing. Earlier rules are evaluated first.

        Args:
            rule_uuid: UUID of the rule to move
            before_uuid: UUID of the rule to move before

        Returns:
            Move result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_dnat_move_rule('rule-to-move', 'target-rule')
            firewall_apply()
            ```
        """
        require_uuid(rule_uuid, "rule to move")
        require_uuid(before_uuid, "target rule")
        return client_manager.firewall.dnat.move_rule_before(rule_uuid, before_uuid)

    # ========== Outbound NAT (SNAT) Tools ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_list_rules(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List outbound NAT (source NAT) rules.

        Outbound NAT controls how internal traffic appears to external networks,
        used for multi-WAN scenarios, specific source IP translation, and advanced
        routing configurations.

        Args:
            search_phrase: Optional text to search for in rules
            limit: Maximum number of rules to return (default 50)

        Returns:
            List of SNAT rules with UUID, interface, source networks, and targets

        Example:
            ```python
            rules = firewall_snat_list_rules()
            ```
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.firewall.source_nat.search_rule(search_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_get_rule(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific outbound NAT rule.

        Args:
            uuid: The UUID of the SNAT rule

        Returns:
            Complete rule configuration including source, destination, and target

        Example:
            ```python
            rule = firewall_snat_get_rule('a1b2c3d4-...')
            ```
        """
        require_uuid(uuid, "SNAT rule")
        return client_manager.firewall.source_nat.get_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_add_rule(
        interface: str,
        source_net: str,
        destination_net: str = "any",
        target_address: Optional[str] = None,
        protocol: Optional[str] = None,
        source_port: Optional[str] = None,
        destination_port: Optional[str] = None,
        description: Optional[str] = None,
        enabled: bool = True,
        log: bool = False,
        static_nat: bool = False,
    ) -> Dict[str, Any]:
        """
        Create an outbound NAT (source NAT) rule.

        Outbound NAT controls how internal traffic is translated when leaving
        the firewall. Common uses:
        - Multi-WAN: Route specific networks through specific WAN interfaces
        - Source IP control: Make traffic appear from a specific IP
        - Port-specific routing: Route specific protocols differently

        Args:
            interface: Outbound interface (e.g., 'wan', 'wan2')
            source_net: Internal network to NAT (e.g., '192.168.1.0/24')
            destination_net: Destination filter (default: 'any')
            target_address: NAT to this IP (default: interface IP)
            protocol: Filter by protocol (optional)
            source_port: Source port filter (optional)
            destination_port: Destination port filter (optional)
            description: Rule description (optional)
            enabled: Enable rule immediately (default: True)
            log: Enable logging (default: False)
            static_nat: Enable 1:1 port mapping (default: False)

        Returns:
            Created rule UUID and status. Call firewall_apply() to activate changes.

        Example:
            Basic LAN to WAN NAT:
            ```python
            result = firewall_snat_add_rule(
                interface='wan',
                source_net='192.168.1.0/24',
                description='LAN to WAN NAT'
            )
            firewall_apply()
            ```

            Multi-WAN: Route DMZ through secondary WAN:
            ```python
            result = firewall_snat_add_rule(
                interface='wan2',
                source_net='10.0.0.0/24',
                description='DMZ via WAN2'
            )
            firewall_apply()
            ```

            Protocol-specific: Route SMTP through specific IP:
            ```python
            result = firewall_snat_add_rule(
                interface='wan',
                source_net='192.168.1.0/24',
                protocol='tcp',
                destination_port='25',
                target_address='203.0.113.50',
                description='SMTP via dedicated IP'
            )
            firewall_apply()
            ```
        """
        rule_data = {
            "rule": {
                "enabled": "1" if enabled else "0",
                "interface": interface,
                "source": source_net,
                "destination": destination_net,
                "log": "1" if log else "0",
                "staticnatport": "1" if static_nat else "0",
            }
        }

        if target_address:
            rule_data["rule"]["target"] = target_address

        if protocol:
            rule_data["rule"]["protocol"] = protocol

        if source_port:
            rule_data["rule"]["sourceport"] = source_port

        if destination_port:
            rule_data["rule"]["dstport"] = destination_port

        if description:
            rule_data["rule"]["description"] = description

        return client_manager.firewall.source_nat.add_rule(rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_update_rule(
        uuid: str,
        interface: Optional[str] = None,
        source_net: Optional[str] = None,
        destination_net: Optional[str] = None,
        target_address: Optional[str] = None,
        protocol: Optional[str] = None,
        source_port: Optional[str] = None,
        destination_port: Optional[str] = None,
        description: Optional[str] = None,
        enabled: Optional[bool] = None,
        log: Optional[bool] = None,
        static_nat: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing outbound NAT rule.

        Only provided parameters will be updated. Omitted parameters remain unchanged.

        Args:
            uuid: The UUID of the rule to update
            interface: Outbound interface
            source_net: Internal network
            destination_net: Destination filter
            target_address: NAT target IP
            protocol: Protocol filter
            source_port: Source port filter
            destination_port: Destination port filter
            description: Rule description
            enabled: Whether rule is enabled
            log: Enable logging
            static_nat: Enable 1:1 port mapping

        Returns:
            Update result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_snat_update_rule(uuid='a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "SNAT rule")
        rule_data = {"rule": {}}

        if interface is not None:
            rule_data["rule"]["interface"] = interface
        if source_net is not None:
            rule_data["rule"]["source"] = source_net
        if destination_net is not None:
            rule_data["rule"]["destination"] = destination_net
        if target_address is not None:
            rule_data["rule"]["target"] = target_address
        if protocol is not None:
            rule_data["rule"]["protocol"] = protocol
        if source_port is not None:
            rule_data["rule"]["sourceport"] = source_port
        if destination_port is not None:
            rule_data["rule"]["dstport"] = destination_port
        if description is not None:
            rule_data["rule"]["description"] = description
        if enabled is not None:
            rule_data["rule"]["enabled"] = "1" if enabled else "0"
        if log is not None:
            rule_data["rule"]["log"] = "1" if log else "0"
        if static_nat is not None:
            rule_data["rule"]["staticnatport"] = "1" if static_nat else "0"

        return client_manager.firewall.source_nat.set_rule(uuid, rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_delete_rule(uuid: str) -> Dict[str, Any]:
        """
        Delete an outbound NAT rule.

        Args:
            uuid: The UUID of the rule to delete

        Returns:
            Deletion result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_snat_delete_rule('a1b2c3d4-...')
            firewall_apply()
            ```
        """
        require_uuid(uuid, "SNAT rule")
        return client_manager.firewall.source_nat.del_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_toggle_rule(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle an outbound NAT rule enabled/disabled.

        Args:
            uuid: The UUID of the rule
            enabled: Set to True to enable, False to disable. Omit to toggle current state.

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_snat_toggle_rule('a1b2c3d4-...', enabled=False)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "SNAT rule")
        return client_manager.firewall.source_nat.toggle_rule(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_toggle_log(uuid: str, log: bool) -> Dict[str, Any]:
        """
        Toggle logging for a specific outbound NAT rule.

        Args:
            uuid: The UUID of the rule
            log: True to enable logging, False to disable

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_snat_toggle_log('a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "SNAT rule")
        return client_manager.firewall.source_nat.toggle_rule_log(uuid, int(log))

    @mcp.tool()
    @handle_sdk_error
    def firewall_snat_move_rule(rule_uuid: str, before_uuid: str) -> Dict[str, Any]:
        """
        Move an outbound NAT rule before another rule.

        Rule order matters for NAT processing. Earlier rules are evaluated first.

        Args:
            rule_uuid: UUID of the rule to move
            before_uuid: UUID of the rule to move before

        Returns:
            Move result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_snat_move_rule('rule-to-move', 'target-rule')
            firewall_apply()
            ```
        """
        require_uuid(rule_uuid, "rule to move")
        require_uuid(before_uuid, "target rule")
        return client_manager.firewall.source_nat.move_rule_before(rule_uuid, before_uuid)

    # ========== 1:1 NAT Tools ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_list_rules(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List 1:1 NAT rules.

        1:1 NAT provides bidirectional translation between an external IP and an
        internal IP, mapping all ports. Used for hosting servers with dedicated
        public IPs.

        Args:
            search_phrase: Optional text to search for in rules
            limit: Maximum number of rules to return (default 50)

        Returns:
            List of 1:1 NAT rules

        Example:
            ```python
            rules = firewall_onetoone_list_rules()
            ```
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.firewall.one_to_one.search_rule(search_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_get_rule(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific 1:1 NAT rule.

        Args:
            uuid: The UUID of the 1:1 NAT rule

        Returns:
            Complete rule configuration

        Example:
            ```python
            rule = firewall_onetoone_get_rule('a1b2c3d4-...')
            ```
        """
        require_uuid(uuid, "1:1 NAT rule")
        return client_manager.firewall.one_to_one.get_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_add_rule(
        interface: str,
        external_ip: str,
        internal_ip: str,
        destination_net: str = "any",
        description: Optional[str] = None,
        enabled: bool = True,
        log: bool = False,
    ) -> Dict[str, Any]:
        """
        Create a 1:1 NAT rule.

        1:1 NAT maps all ports on an external IP to an internal IP bidirectionally.
        This is ideal for:
        - Hosting multiple servers with dedicated public IPs
        - Providing full bidirectional access to an internal host
        - Simplifying firewall rules (no need for individual port forwards)

        Args:
            interface: Interface with external IP (e.g., 'wan')
            external_ip: Public IP address
            internal_ip: Internal IP to map to
            destination_net: Destination filter (default: 'any')
            description: Rule description (optional)
            enabled: Enable rule immediately (default: True)
            log: Enable logging (default: False)

        Returns:
            Created rule UUID and status. Call firewall_apply() to activate changes.

        Example:
            Map public IP to internal server:
            ```python
            result = firewall_onetoone_add_rule(
                interface='wan',
                external_ip='203.0.113.50',
                internal_ip='192.168.1.100',
                description='Web server public IP'
            )
            firewall_apply()
            ```
        """
        rule_data = {
            "rule": {
                "enabled": "1" if enabled else "0",
                "interface": interface,
                "external": external_ip,
                "source": internal_ip,
                "destination": destination_net,
                "log": "1" if log else "0",
            }
        }

        if description:
            rule_data["rule"]["description"] = description

        return client_manager.firewall.one_to_one.add_rule(rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_update_rule(
        uuid: str,
        interface: Optional[str] = None,
        external_ip: Optional[str] = None,
        internal_ip: Optional[str] = None,
        destination_net: Optional[str] = None,
        description: Optional[str] = None,
        enabled: Optional[bool] = None,
        log: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing 1:1 NAT rule.

        Only provided parameters will be updated. Omitted parameters remain unchanged.

        Args:
            uuid: The UUID of the rule to update
            interface: Interface with external IP
            external_ip: Public IP address
            internal_ip: Internal IP
            destination_net: Destination filter
            description: Rule description
            enabled: Whether rule is enabled
            log: Enable logging

        Returns:
            Update result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_onetoone_update_rule(uuid='a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "1:1 NAT rule")
        rule_data = {"rule": {}}

        if interface is not None:
            rule_data["rule"]["interface"] = interface
        if external_ip is not None:
            rule_data["rule"]["external"] = external_ip
        if internal_ip is not None:
            rule_data["rule"]["source"] = internal_ip
        if destination_net is not None:
            rule_data["rule"]["destination"] = destination_net
        if description is not None:
            rule_data["rule"]["description"] = description
        if enabled is not None:
            rule_data["rule"]["enabled"] = "1" if enabled else "0"
        if log is not None:
            rule_data["rule"]["log"] = "1" if log else "0"

        return client_manager.firewall.one_to_one.set_rule(uuid, rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_delete_rule(uuid: str) -> Dict[str, Any]:
        """
        Delete a 1:1 NAT rule.

        Args:
            uuid: The UUID of the rule to delete

        Returns:
            Deletion result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_onetoone_delete_rule('a1b2c3d4-...')
            firewall_apply()
            ```
        """
        require_uuid(uuid, "1:1 NAT rule")
        return client_manager.firewall.one_to_one.del_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_toggle_rule(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle a 1:1 NAT rule enabled/disabled.

        Args:
            uuid: The UUID of the rule
            enabled: Set to True to enable, False to disable. Omit to toggle current state.

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_onetoone_toggle_rule('a1b2c3d4-...', enabled=False)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "1:1 NAT rule")
        return client_manager.firewall.one_to_one.toggle_rule(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_toggle_log(uuid: str, log: bool) -> Dict[str, Any]:
        """
        Toggle logging for a specific 1:1 NAT rule.

        Args:
            uuid: The UUID of the rule
            log: True to enable logging, False to disable

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_onetoone_toggle_log('a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "1:1 NAT rule")
        return client_manager.firewall.one_to_one.toggle_rule_log(uuid, int(log))

    @mcp.tool()
    @handle_sdk_error
    def firewall_onetoone_move_rule(rule_uuid: str, before_uuid: str) -> Dict[str, Any]:
        """
        Move a 1:1 NAT rule before another rule.

        Args:
            rule_uuid: UUID of the rule to move
            before_uuid: UUID of the rule to move before

        Returns:
            Move result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_onetoone_move_rule('rule-to-move', 'target-rule')
            firewall_apply()
            ```
        """
        require_uuid(rule_uuid, "rule to move")
        require_uuid(before_uuid, "target rule")
        return client_manager.firewall.one_to_one.move_rule_before(rule_uuid, before_uuid)

    # ========== IPv6 NPT Tools ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_list_rules(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List IPv6 Network Prefix Translation (NPTv6) rules.

        NPTv6 provides stateless 1:1 translation between IPv6 prefixes, similar
        to NAT but preserving the end-to-end nature of IPv6.

        Args:
            search_phrase: Optional text to search for in rules
            limit: Maximum number of rules to return (default 50)

        Returns:
            List of NPTv6 rules

        Example:
            ```python
            rules = firewall_npt_list_rules()
            ```
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.firewall.npt.search_rule(search_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_get_rule(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific NPTv6 rule.

        Args:
            uuid: The UUID of the NPT rule

        Returns:
            Complete rule configuration

        Example:
            ```python
            rule = firewall_npt_get_rule('a1b2c3d4-...')
            ```
        """
        require_uuid(uuid, "NPT rule")
        return client_manager.firewall.npt.get_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_add_rule(
        interface: str,
        source_prefix: str,
        destination_prefix: str,
        description: Optional[str] = None,
        enabled: bool = True,
    ) -> Dict[str, Any]:
        """
        Create an IPv6 Network Prefix Translation rule.

        NPTv6 translates between IPv6 prefixes while maintaining the end-to-end
        principle of IPv6. Common use cases:
        - Multi-homing with provider-independent addressing
        - IPv6 prefix renumbering
        - Privacy/topology hiding

        Args:
            interface: Interface to apply NPT (e.g., 'wan')
            source_prefix: Internal IPv6 prefix (e.g., 'fd00::/48')
            destination_prefix: External IPv6 prefix (e.g., '2001:db8::/48')
            description: Rule description (optional)
            enabled: Enable rule immediately (default: True)

        Returns:
            Created rule UUID and status. Call firewall_apply() to activate changes.

        Example:
            Translate ULA to global unicast:
            ```python
            result = firewall_npt_add_rule(
                interface='wan',
                source_prefix='fd00:1234::/48',
                destination_prefix='2001:db8:abcd::/48',
                description='ULA to GUA translation'
            )
            firewall_apply()
            ```
        """
        rule_data = {
            "rule": {
                "enabled": "1" if enabled else "0",
                "interface": interface,
                "source": source_prefix,
                "destination": destination_prefix,
            }
        }

        if description:
            rule_data["rule"]["description"] = description

        return client_manager.firewall.npt.add_rule(rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_update_rule(
        uuid: str,
        interface: Optional[str] = None,
        source_prefix: Optional[str] = None,
        destination_prefix: Optional[str] = None,
        description: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing NPTv6 rule.

        Only provided parameters will be updated. Omitted parameters remain unchanged.

        Args:
            uuid: The UUID of the rule to update
            interface: Interface to apply NPT
            source_prefix: Internal IPv6 prefix
            destination_prefix: External IPv6 prefix
            description: Rule description
            enabled: Whether rule is enabled

        Returns:
            Update result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_npt_update_rule(uuid='a1b2c3d4-...', enabled=False)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "NPT rule")
        rule_data = {"rule": {}}

        if interface is not None:
            rule_data["rule"]["interface"] = interface
        if source_prefix is not None:
            rule_data["rule"]["source"] = source_prefix
        if destination_prefix is not None:
            rule_data["rule"]["destination"] = destination_prefix
        if description is not None:
            rule_data["rule"]["description"] = description
        if enabled is not None:
            rule_data["rule"]["enabled"] = "1" if enabled else "0"

        return client_manager.firewall.npt.set_rule(uuid, rule_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_delete_rule(uuid: str) -> Dict[str, Any]:
        """
        Delete an NPTv6 rule.

        Args:
            uuid: The UUID of the rule to delete

        Returns:
            Deletion result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_npt_delete_rule('a1b2c3d4-...')
            firewall_apply()
            ```
        """
        require_uuid(uuid, "NPT rule")
        return client_manager.firewall.npt.del_rule(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_toggle_rule(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle an NPTv6 rule enabled/disabled.

        Args:
            uuid: The UUID of the rule
            enabled: Set to True to enable, False to disable. Omit to toggle current state.

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_npt_toggle_rule('a1b2c3d4-...', enabled=False)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "NPT rule")
        return client_manager.firewall.npt.toggle_rule(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_toggle_log(uuid: str, log: bool) -> Dict[str, Any]:
        """
        Toggle logging for a specific NPTv6 rule.

        Args:
            uuid: The UUID of the rule
            log: True to enable logging, False to disable

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_npt_toggle_log('a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "NPT rule")
        return client_manager.firewall.npt.toggle_rule_log(uuid, int(log))

    @mcp.tool()
    @handle_sdk_error
    def firewall_npt_move_rule(rule_uuid: str, before_uuid: str) -> Dict[str, Any]:
        """
        Move an NPTv6 rule before another rule.

        Args:
            rule_uuid: UUID of the rule to move
            before_uuid: UUID of the rule to move before

        Returns:
            Move result. Call firewall_apply() to activate changes.

        Example:
            ```python
            firewall_npt_move_rule('rule-to-move', 'target-rule')
            firewall_apply()
            ```
        """
        require_uuid(rule_uuid, "rule to move")
        require_uuid(before_uuid, "target rule")
        return client_manager.firewall.npt.move_rule_before(rule_uuid, before_uuid)
