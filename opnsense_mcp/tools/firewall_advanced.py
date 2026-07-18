"""Advanced Firewall MCP tools for OPNsense

Provides advanced firewall features including:
- Alias utilities (runtime management)
- Filter advanced features
- Configuration backup and restore
- Migration tools
"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_firewall_advanced_tools(mcp, client_manager: ClientManager):
    """Register all advanced firewall MCP tools"""

    # ========== Alias Advanced Features ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_toggle(uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle an alias enabled/disabled.

        Args:
            uuid: The UUID of the alias
            enabled: Set to True to enable, False to disable. Omit to toggle current state.

        Returns:
            Toggle result. Call firewall_reconfigure_aliases() to activate changes.

        Example:
            Temporarily disable an alias:
            ```python
            firewall_alias_toggle('a1b2c3d4-...', enabled=False)
            firewall_reconfigure_aliases()
            ```
        """
        require_uuid(uuid, "alias")
        return client_manager.firewall.alias.toggle_item(uuid, enabled)

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_import(
        alias_data: Dict[str, Any],
        overwrite: bool = False,
    ) -> Dict[str, Any]:
        """
        Import aliases from backup data.

        Used for disaster recovery, configuration migration, or bulk alias creation.
        The alias_data format matches the output from firewall_alias_export().

        Args:
            alias_data: Alias configuration data (from firewall_alias_export)
            overwrite: Whether to overwrite existing aliases (default: False)

        Returns:
            Import result showing number of aliases imported

        Example:
            Restore aliases from backup:
            ```python
            # First, load backup data
            import json
            with open('alias_backup.json') as f:
                backup = json.load(f)

            # Import (will skip existing if overwrite=False)
            result = firewall_alias_import(backup, overwrite=False)
            firewall_reconfigure_aliases()
            ```

            Overwrite all aliases with backup:
            ```python
            result = firewall_alias_import(backup, overwrite=True)
            firewall_reconfigure_aliases()
            ```
        """
        import_data = {"aliases": alias_data}
        if overwrite:
            import_data["overwrite"] = "1"
        return client_manager.firewall.alias.import_data(import_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_export() -> Dict[str, Any]:
        """
        Export all aliases to JSON for backup.

        Creates a complete backup of all alias configurations that can be
        restored using firewall_alias_import().

        Returns:
            Complete alias configuration data in JSON format

        Example:
            Backup all aliases:
            ```python
            backup = firewall_alias_export()

            # Save to file
            import json
            with open('alias_backup.json', 'w') as f:
                json.dump(backup, f, indent=2)
            ```

            Copy aliases to another firewall:
            ```python
            # On source firewall
            backup = firewall_alias_export()

            # On destination firewall
            firewall_alias_import(backup, overwrite=True)
            firewall_reconfigure_aliases()
            ```
        """
        return client_manager.firewall.alias.export()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_get_geoip() -> Dict[str, Any]:
        """
        Get GeoIP database information.

        Returns details about the GeoIP database used for geographic-based aliases.

        Returns:
            GeoIP database version, update time, and status

        Example:
            ```python
            geoip_info = firewall_alias_get_geoip()
            print(f"Database version: {geoip_info.get('version')}")
            ```
        """
        return client_manager.firewall.alias.get_geoip()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_get_table_size() -> Dict[str, Any]:
        """
        Get firewall alias table size statistics.

        Shows memory usage and entry counts for firewall alias tables,
        useful for performance monitoring and capacity planning.

        Returns:
            Table size information including entry counts and memory usage

        Example:
            ```python
            stats = firewall_alias_get_table_size()
            print(f"Total entries: {stats.get('total')}")
            ```
        """
        return client_manager.firewall.alias.get_table_size()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_list_countries() -> Dict[str, Any]:
        """
        List available countries for GeoIP aliases.

        Returns the list of country codes and names that can be used in
        GeoIP-based aliases for geographic blocking or allowing.

        Returns:
            Dictionary of country codes and names

        Example:
            ```python
            countries = firewall_alias_list_countries()
            # Use country codes when creating GeoIP aliases
            firewall_add_alias(
                name='block_country',
                alias_type='geoip',
                content='CN,RU,KP'  # China, Russia, North Korea
            )
            ```
        """
        return client_manager.firewall.alias.list_countries()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_list_network_aliases() -> Dict[str, Any]:
        """
        List only network-type aliases.

        Returns aliases of type 'network' or 'host', excluding ports, URLs, and GeoIP.
        Useful for populating network selection fields.

        Returns:
            List of network aliases

        Example:
            ```python
            networks = firewall_alias_list_network_aliases()
            # Use in rule source/destination selection
            ```
        """
        return client_manager.firewall.alias.list_network_aliases()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_list_user_groups() -> Dict[str, Any]:
        """
        List user groups available for use in aliases.

        User groups can be referenced in firewall rules for user-based policies.

        Returns:
            List of user groups

        Example:
            ```python
            groups = firewall_alias_list_user_groups()
            ```
        """
        return client_manager.firewall.alias.list_user_groups()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_get_settings() -> Dict[str, Any]:
        """
        Get global alias configuration settings.

        Returns system-wide alias settings such as default behaviors,
        table sizes, and other global options.

        Returns:
            Global alias settings

        Example:
            ```python
            settings = firewall_alias_get_settings()
            ```
        """
        return client_manager.firewall.alias.get()

    # ========== Alias Runtime Utilities ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_util_add(alias: str, address: str) -> Dict[str, Any]:
        """
        Add an entry to a running alias table.

        This adds an IP address or network to an alias's runtime table without
        modifying the alias configuration. Changes are temporary and lost on reboot
        unless the alias configuration is also updated.

        Args:
            alias: Alias name
            address: IP address or network to add (e.g., '192.168.1.100' or '10.0.0.0/24')

        Returns:
            Add result

        Example:
            Temporarily block an IP by adding to block list:
            ```python
            # Add to existing blocklist alias
            firewall_alias_util_add('blocklist', '203.0.113.50')
            ```

            Emergency blocking:
            ```python
            # Quickly add attacker IP to runtime table
            firewall_alias_util_add('malicious_ips', '198.51.100.123')
            # The rule using 'malicious_ips' immediately blocks this IP
            ```

        Note:
            For permanent changes, use firewall_update_alias() to modify the
            alias configuration, then call firewall_reconfigure_aliases().
        """
        return client_manager.firewall.alias_util.add(f"{alias}/{address}")

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_util_delete(alias: str, address: str) -> Dict[str, Any]:
        """
        Remove an entry from a running alias table.

        This removes an IP address or network from an alias's runtime table without
        modifying the alias configuration. Changes are temporary.

        Args:
            alias: Alias name
            address: IP address or network to remove

        Returns:
            Delete result

        Example:
            Remove false positive from blocklist:
            ```python
            firewall_alias_util_delete('blocklist', '192.0.2.50')
            ```
        """
        return client_manager.firewall.alias_util.delete(f"{alias}/{address}")

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_util_flush(alias: str) -> Dict[str, Any]:
        """
        Clear all entries from a running alias table.

        This empties an alias's runtime table without deleting the alias itself.
        The alias configuration remains, but all entries are removed. Changes are
        temporary until the alias is reconfigured.

        Args:
            alias: Alias name to flush

        Returns:
            Flush result

        Example:
            Clear temporary blocklist:
            ```python
            firewall_alias_util_flush('temp_blocklist')
            # All IPs removed from runtime table
            # Alias still exists but is empty
            ```

            Emergency clear during attack mitigation:
            ```python
            # Clear dynamic blocklist to start fresh
            firewall_alias_util_flush('dynamic_blocks')
            ```
        """
        return client_manager.firewall.alias_util.flush(alias)

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_util_find_references(alias: str) -> Dict[str, Any]:
        """
        Find all firewall rules and NAT rules using a specific alias.

        This is critical before deleting an alias to ensure you don't break
        existing rules. Shows everywhere the alias is referenced.

        Args:
            alias: Alias name to search for

        Returns:
            List of rules and locations where the alias is used

        Example:
            Check dependencies before deletion:
            ```python
            refs = firewall_alias_util_find_references('old_servers')
            if refs.get('references'):
                print(f"Alias used in {len(refs['references'])} places")
                # Update or remove those rules first
            else:
                # Safe to delete
                firewall_delete_alias(uuid)
            ```

            Audit alias usage:
            ```python
            # Find all rules using a specific alias
            usage = firewall_alias_util_find_references('internal_networks')
            for ref in usage.get('references', []):
                print(f"Used in: {ref.get('description')}")
            ```
        """
        return client_manager.firewall.alias_util.find_references({"alias": alias})

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_util_list_all() -> Dict[str, Any]:
        """
        List all runtime aliases.

        Returns all aliases currently loaded in the firewall's runtime tables,
        showing the actual active aliases regardless of configuration state.

        Returns:
            List of all runtime aliases

        Example:
            ```python
            runtime_aliases = firewall_alias_util_list_all()
            for alias in runtime_aliases.get('aliases', []):
                print(f"Active alias: {alias}")
            ```
        """
        return client_manager.firewall.alias_util.aliases()

    @mcp.tool()
    @handle_sdk_error
    def firewall_alias_util_update_bogons() -> Dict[str, Any]:
        """
        Update the bogon address database.

        Bogons are IP addresses that should not appear on the public internet
        (private ranges, reserved addresses, etc.). This updates the database
        used for bogon filtering.

        Returns:
            Update result

        Example:
            Update bogon database monthly:
            ```python
            result = firewall_alias_util_update_bogons()
            if result.get('status') == 'ok':
                print("Bogon database updated successfully")
            ```
        """
        return client_manager.firewall.alias_util.update_bogons()

    # ========== Filter Rule Backup/Restore ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_download_rules() -> Dict[str, Any]:
        """
        Download/export all filter rules for backup.

        Creates a complete backup of all firewall filter rules that can be
        restored using firewall_filter_upload_rules().

        Returns:
            Complete filter rule configuration in JSON format

        Example:
            Backup filter rules:
            ```python
            backup = firewall_filter_download_rules()

            # Save to file
            import json
            with open('filter_rules_backup.json', 'w') as f:
                json.dump(backup, f, indent=2)
            ```

            Pre-change backup:
            ```python
            # Before making major changes
            backup = firewall_filter_download_rules()
            # Make changes...
            # If something goes wrong:
            # firewall_filter_upload_rules(backup)
            ```
        """
        return client_manager.firewall.filter.download_rules()

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_upload_rules(rule_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Upload/restore filter rules from backup.

        Restores firewall filter rules from a backup created with
        firewall_filter_download_rules(). This will replace current rules.

        Args:
            rule_data: Filter rule configuration data (from firewall_filter_download_rules)

        Returns:
            Upload result

        Example:
            Restore from backup:
            ```python
            # Load backup
            import json
            with open('filter_rules_backup.json') as f:
                backup = json.load(f)

            # Restore rules
            result = firewall_filter_upload_rules(backup)
            firewall_apply()
            ```

        Warning:
            This replaces existing rules. Always backup current configuration first.
        """
        return client_manager.firewall.filter.upload_rules(rule_data)

    # ========== Filter Advanced Features ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_toggle_log(uuid: str, log: bool) -> Dict[str, Any]:
        """
        Toggle logging for a specific filter rule.

        Args:
            uuid: The UUID of the filter rule
            log: True to enable logging, False to disable

        Returns:
            Toggle result. Call firewall_apply() to activate changes.

        Example:
            Enable logging for debugging:
            ```python
            firewall_filter_toggle_log('a1b2c3d4-...', log=True)
            firewall_apply()
            ```
        """
        require_uuid(uuid, "filter rule")
        return client_manager.firewall.filter.toggle_rule_log(uuid, int(log))

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_flush_inspect_cache() -> Dict[str, Any]:
        """
        Flush the firewall inspection cache.

        Clears the state table inspection cache. Useful when troubleshooting
        connection issues or after significant rule changes.

        Returns:
            Flush result

        Example:
            Clear cache after major changes:
            ```python
            # After changing inspection rules
            firewall_filter_flush_inspect_cache()
            ```
        """
        return client_manager.firewall.filter.flush_inspect_cache()

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_cancel_rollback(revision: str) -> Dict[str, Any]:
        """
        Cancel a pending firewall configuration rollback.

        When a rollback is scheduled (after apply with automatic rollback),
        this cancels it. Used when you've verified changes are working correctly.

        Args:
            revision: Rollback revision identifier

        Returns:
            Cancel result

        Example:
            Confirm changes after testing:
            ```python
            # After applying changes with automatic rollback
            # Test your changes...
            # If everything works:
            firewall_filter_cancel_rollback('12345')
            ```
        """
        return client_manager.firewall.filter.cancel_rollback(revision)

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_get_settings() -> Dict[str, Any]:
        """
        Get global filter configuration settings.

        Returns system-wide firewall filter settings such as default policies,
        optimization options, and other global configuration.

        Returns:
            Global filter settings

        Example:
            ```python
            settings = firewall_filter_get_settings()
            print(f"Default deny: {settings.get('default_deny')}")
            ```
        """
        return client_manager.firewall.filter.get()

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_list_network_options() -> Dict[str, Any]:
        """
        Get network selection options for filter rules.

        Returns available network options (aliases, interfaces, special networks)
        that can be used in filter rule source/destination fields. Useful for
        building UI or validating rule parameters.

        Returns:
            Available network selection options

        Example:
            ```python
            options = firewall_filter_list_network_options()
            # Use to populate network selection in automated rule creation
            ```
        """
        return client_manager.firewall.filter.list_network_select_options()

    @mcp.tool()
    @handle_sdk_error
    def firewall_filter_list_port_options() -> Dict[str, Any]:
        """
        Get port selection options for filter rules.

        Returns available port options (aliases, well-known ports) that can be
        used in filter rule port fields. Useful for building UI or validating
        rule parameters.

        Returns:
            Available port selection options

        Example:
            ```python
            options = firewall_filter_list_port_options()
            # Use to populate port selection in automated rule creation
            ```
        """
        return client_manager.firewall.filter.list_port_select_options()

    # ========== Migration Tools ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_migration_download_rules() -> Dict[str, Any]:
        """
        Download legacy firewall rules for migration.

        Exports rules in legacy format for migration purposes. Used when
        migrating from older OPNsense versions or pfSense.

        Returns:
            Legacy rules data in migration format

        Example:
            Export for migration:
            ```python
            legacy_rules = firewall_migration_download_rules()

            # Save for migration to new system
            import json
            with open('legacy_rules.json', 'w') as f:
                json.dump(legacy_rules, f)
            ```
        """
        return client_manager.firewall.migration.download_rules()

    @mcp.tool()
    @handle_sdk_error
    def firewall_migration_flush() -> Dict[str, Any]:
        """
        Flush/clear legacy migration rules.

        Removes legacy rules from the migration queue. Use after completing
        a migration to clean up temporary migration data.

        Returns:
            Flush result

        Example:
            Clean up after migration:
            ```python
            # After successfully migrating rules
            firewall_migration_flush()
            ```
        """
        return client_manager.firewall.migration.flush()
