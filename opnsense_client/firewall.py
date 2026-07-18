"""OPNsense Firewall API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class FilterController:
    """Filter Controller - Firewall rule management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/filter'

    def search_rule(
        self,
        search_data: Optional[Dict[str, Any]] = None,
        interface: Optional[str] = None,
        category: Optional[str] = None,
        show_all: bool = False,
        row_count: int = 50,
        current_page: int = 0,
    ) -> Dict[str, Any]:
        """
        Search firewall rules with optional filtering

        Args:
            search_data: Optional search parameters dict (legacy style)
            interface: Filter by interface name (e.g., 'wan', 'lan')
            category: Filter by category UUID
            show_all: Show all rules without pagination
            row_count: Maximum rows to return (default: 50)
            current_page: Page number for pagination (default: 0)

        Returns:
            Search results with matching firewall rules

        Note:
            OPNsense interface filtering quirk: single interface works correctly,
            but multiple interfaces returns all rules. Call multiple times for
            multi-interface filtering.

        Raises:
            ValueError: If both search_data and explicit parameters are provided
        """
        # Detect explicit params
        has_explicit_params = any([
            interface, category, show_all,
            row_count != 50, current_page != 0
        ])

        # Prevent ambiguity
        if search_data and has_explicit_params:
            raise ValueError(
                "Cannot use both 'search_data' dict and explicit parameters"
            )

        # Build search_data from explicit parameters
        if has_explicit_params:
            search_data = {}
            if interface:
                search_data['interface'] = interface
            if category:
                search_data['category'] = category
            if show_all:
                search_data['current'] = 1
                search_data['rowCount'] = -1
            else:
                search_data['current'] = current_page
                search_data['rowCount'] = row_count

        # Execute request (existing logic)
        if search_data:
            return self.client.post(f'{self.base}/searchRule', json=search_data)
        return self.client.get(f'{self.base}/searchRule')

    def get_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get firewall rule details

        Args:
            uuid: Optional rule UUID. If not provided, returns all rules.

        Returns:
            Rule details or all rules
        """
        endpoint = f'{self.base}/getRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def set_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update firewall rule

        Args:
            uuid: Rule UUID
            data: Rule configuration data (will be automatically wrapped in "rule" key)

        Returns:
            Update result
        """
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/setRule/{uuid}', json=data)

    def add_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new firewall rule

        Args:
            data: Rule configuration data (will be automatically wrapped in "rule" key)

        Returns:
            Created rule UUID
        """
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/addRule', json=data)

    def del_rule(self, uuid: str) -> Dict[str, Any]:
        """
        Delete firewall rule

        Args:
            uuid: Rule UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delRule/{uuid}')

    def toggle_rule(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle firewall rule enabled/disabled

        Args:
            uuid: Rule UUID
            enabled: Optional specific state (True/False). If not provided, toggles current state.

        Returns:
            Toggle result
        """
        endpoint = f'{self.base}/toggleRule/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def apply(self) -> Dict[str, Any]:
        """
        Apply firewall configuration changes

        Returns:
            Apply result
        """
        return self.client.post(f'{self.base}/apply')

    def revert(self) -> Dict[str, Any]:
        """
        Revert to previous firewall configuration

        Returns:
            Revert result
        """
        return self.client.post(f'{self.base}/revert')

    def savepoint(self) -> Dict[str, Any]:
        """
        Create configuration checkpoint/savepoint

        Returns:
            Savepoint result
        """
        return self.client.post(f'{self.base}/savepoint')

    def download_rules(self) -> Dict[str, Any]:
        """
        Download firewall rules

        Returns:
            Firewall rules data
        """
        return self.client.get(f'{self.base}/downloadRules')

    def upload_rules(self) -> Dict[str, Any]:
        """
        Upload firewall rules

        Returns:
            Upload result
        """
        return self.client.post(f'{self.base}/uploadRules')

    def move_rule_before(self, selected_uuid: str, target_uuid: str) -> Dict[str, Any]:
        """
        Move a firewall rule before another rule

        Args:
            selected_uuid: UUID of the rule to move
            target_uuid: UUID of the target rule to move before

        Returns:
            Move result
        """
        return self.client.post(f'{self.base}/moveRuleBefore/{selected_uuid}/{target_uuid}')

    def get_interface_list(self) -> Dict[str, Any]:
        """
        Get list of available interfaces for firewall rules

        Returns:
            List of interfaces
        """
        return self.client.get(f'{self.base}/getInterfaceList')

    def toggle_rule_log(self, uuid: str, log: int) -> Dict[str, Any]:
        """
        Toggle logging for a specific firewall rule

        Args:
            uuid: Rule UUID
            log: Log flag (0 or 1)

        Returns:
            Toggle result
        """
        return self.client.get(f'{self.base}/toggleRuleLog/{uuid}/{log}')

    def flush_inspect_cache(self) -> Dict[str, Any]:
        """
        Flush firewall inspection cache

        Returns:
            Flush result
        """
        return self.client.post(f'{self.base}/flushInspectCache')

    def cancel_rollback(self, rollback_revision: str) -> Dict[str, Any]:
        """
        Cancel pending rollback

        Args:
            rollback_revision: Rollback revision identifier

        Returns:
            Cancel result
        """
        return self.client.post(f'{self.base}/cancelRollback/{rollback_revision}')

    def get(self) -> Dict[str, Any]:
        """
        Get filter configuration

        Returns:
            Filter configuration data
        """
        return self.client.get(f'{self.base}/get')

    def list_categories(self) -> Dict[str, Any]:
        """
        List available rule categories

        Returns:
            List of categories
        """
        return self.client.get(f'{self.base}/listCategories')

    def list_network_select_options(self) -> Dict[str, Any]:
        """
        Get network selection options for UI

        Returns:
            Network select options
        """
        return self.client.get(f'{self.base}/listNetworkSelectOptions')

    def list_port_select_options(self) -> Dict[str, Any]:
        """
        Get port selection options for UI

        Returns:
            Port select options
        """
        return self.client.get(f'{self.base}/listPortSelectOptions')


class FilterUtilController:
    """Filter Util Controller - Firewall utilities"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/filter_util'

    def rule_stats(self) -> Dict[str, Any]:
        """
        Get firewall rule traffic statistics

        Returns:
            Rule statistics including packet/byte counts
        """
        return self.client.get(f'{self.base}/ruleStats')


class AliasController:
    """Alias Controller - IP/Port alias management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/alias'

    def search_item(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search aliases

        Args:
            search_data: Optional search parameters

        Returns:
            Search results with matching aliases
        """
        if search_data:
            return self.client.post(f'{self.base}/searchItem', json=search_data)
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get alias details

        Args:
            uuid: Optional alias UUID. If not provided, returns all aliases.

        Returns:
            Alias details or all aliases
        """
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new alias

        Args:
            data: Alias configuration data

        Returns:
            Created alias UUID
        """
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update alias

        Args:
            uuid: Alias UUID
            data: Alias configuration data

        Returns:
            Update result
        """
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """
        Delete alias

        Args:
            uuid: Alias UUID to delete

        Returns:
            Deletion result
        """
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def toggle_item(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        Toggle alias enabled/disabled

        Args:
            uuid: Alias UUID
            enabled: Optional specific state (True/False). If not provided, toggles current state.

        Returns:
            Toggle result
        """
        endpoint = f'{self.base}/toggleItem/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def reconfigure(self) -> Dict[str, Any]:
        """
        Reconfigure/reload aliases

        Returns:
            Reconfigure result
        """
        return self.client.post(f'{self.base}/reconfigure')

    def get(self) -> Dict[str, Any]:
        """
        Get alias configuration

        Returns:
            Alias configuration data
        """
        return self.client.get(f'{self.base}/get')

    def set(self) -> Dict[str, Any]:
        """
        Set alias configuration

        Returns:
            Set result
        """
        return self.client.post(f'{self.base}/set')

    def export(self) -> Dict[str, Any]:
        """
        Export aliases (supports both GET and POST)

        Returns:
            Exported alias data
        """
        return self.client.get(f'{self.base}/export')

    def import_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Import alias data

        Args:
            data: Alias data to import

        Returns:
            Import result
        """
        return self.client.post(f'{self.base}/import', json=data)

    def get_alias_uuid(self, name: str) -> Dict[str, Any]:
        """
        Get alias UUID by name

        Args:
            name: Alias name

        Returns:
            Alias UUID
        """
        return self.client.get(f'{self.base}/getAliasUUID/{name}')

    def get_geoip(self) -> Dict[str, Any]:
        """
        Get GeoIP information

        Returns:
            GeoIP data
        """
        return self.client.get(f'{self.base}/getGeoIP')

    def get_table_size(self) -> Dict[str, Any]:
        """
        Get alias table size information

        Returns:
            Table size data
        """
        return self.client.get(f'{self.base}/getTableSize')

    def list_categories(self) -> Dict[str, Any]:
        """
        List available alias categories

        Returns:
            List of categories
        """
        return self.client.get(f'{self.base}/listCategories')

    def list_countries(self) -> Dict[str, Any]:
        """
        List available countries for GeoIP aliases

        Returns:
            List of countries
        """
        return self.client.get(f'{self.base}/listCountries')

    def list_network_aliases(self) -> Dict[str, Any]:
        """
        List network aliases

        Returns:
            List of network aliases
        """
        return self.client.get(f'{self.base}/listNetworkAliases')

    def list_user_groups(self) -> Dict[str, Any]:
        """
        List user groups available for aliases

        Returns:
            List of user groups
        """
        return self.client.get(f'{self.base}/listUserGroups')


class DNatController:
    """DNAT Controller - Port forwarding / Destination NAT"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/d_nat'

    def search_rule(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search DNAT rules"""
        if search_data:
            return self.client.post(f'{self.base}/searchRule', json=search_data)
        return self.client.get(f'{self.base}/searchRule')

    def get_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get DNAT rule details"""
        endpoint = f'{self.base}/getRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new DNAT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/addRule', json=data)

    def set_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DNAT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/setRule/{uuid}', json=data)

    def del_rule(self, uuid: str) -> Dict[str, Any]:
        """Delete DNAT rule"""
        return self.client.post(f'{self.base}/delRule/{uuid}')

    def toggle_rule(self, uuid: str, disabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle DNAT rule"""
        endpoint = f'{self.base}/toggleRule/{uuid}'
        if disabled is not None:
            endpoint += f'/{int(disabled)}'
        return self.client.post(endpoint)

    def toggle_rule_log(self, uuid: str, log: int) -> Dict[str, Any]:
        """Toggle logging for DNAT rule"""
        return self.client.get(f'{self.base}/toggleRuleLog/{uuid}/{log}')

    def move_rule_before(self, selected_uuid: str, target_uuid: str) -> Dict[str, Any]:
        """Move DNAT rule before another"""
        return self.client.get(f'{self.base}/moveRuleBefore/{selected_uuid}/{target_uuid}')


class SourceNatController:
    """Source NAT Controller - Outbound NAT"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/source_nat'

    def search_rule(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search source NAT rules"""
        if search_data:
            return self.client.post(f'{self.base}/searchRule', json=search_data)
        return self.client.get(f'{self.base}/searchRule')

    def get_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get source NAT rule details"""
        endpoint = f'{self.base}/getRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new source NAT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/addRule', json=data)

    def set_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update source NAT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/setRule/{uuid}', json=data)

    def del_rule(self, uuid: str) -> Dict[str, Any]:
        """Delete source NAT rule"""
        return self.client.post(f'{self.base}/delRule/{uuid}')

    def toggle_rule(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle source NAT rule"""
        endpoint = f'{self.base}/toggleRule/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def toggle_rule_log(self, uuid: str, log: int) -> Dict[str, Any]:
        """Toggle logging for source NAT rule"""
        return self.client.get(f'{self.base}/toggleRuleLog/{uuid}/{log}')

    def move_rule_before(self, selected_uuid: str, target_uuid: str) -> Dict[str, Any]:
        """Move source NAT rule before another"""
        return self.client.get(f'{self.base}/moveRuleBefore/{selected_uuid}/{target_uuid}')


class OneToOneController:
    """1:1 NAT Controller"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/one_to_one'

    def search_rule(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search 1:1 NAT rules"""
        if search_data:
            return self.client.post(f'{self.base}/searchRule', json=search_data)
        return self.client.get(f'{self.base}/searchRule')

    def get_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get 1:1 NAT rule details"""
        endpoint = f'{self.base}/getRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new 1:1 NAT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/addRule', json=data)

    def set_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update 1:1 NAT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/setRule/{uuid}', json=data)

    def del_rule(self, uuid: str) -> Dict[str, Any]:
        """Delete 1:1 NAT rule"""
        return self.client.post(f'{self.base}/delRule/{uuid}')

    def toggle_rule(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle 1:1 NAT rule"""
        endpoint = f'{self.base}/toggleRule/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def toggle_rule_log(self, uuid: str, log: int) -> Dict[str, Any]:
        """Toggle logging for 1:1 NAT rule"""
        return self.client.get(f'{self.base}/toggleRuleLog/{uuid}/{log}')

    def move_rule_before(self, selected_uuid: str, target_uuid: str) -> Dict[str, Any]:
        """Move 1:1 NAT rule before another"""
        return self.client.get(f'{self.base}/moveRuleBefore/{selected_uuid}/{target_uuid}')


class NptController:
    """NPT Controller - IPv6 Network Prefix Translation"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/npt'

    def search_rule(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search NPT rules"""
        if search_data:
            return self.client.post(f'{self.base}/searchRule', json=search_data)
        return self.client.get(f'{self.base}/searchRule')

    def get_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get NPT rule details"""
        endpoint = f'{self.base}/getRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new NPT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/addRule', json=data)

    def set_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update NPT rule"""
        # Wrap data in "rule" key if not already wrapped (per API spec)
        if 'rule' not in data:
            data = {'rule': data}
        return self.client.post(f'{self.base}/setRule/{uuid}', json=data)

    def del_rule(self, uuid: str) -> Dict[str, Any]:
        """Delete NPT rule"""
        return self.client.post(f'{self.base}/delRule/{uuid}')

    def toggle_rule(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle NPT rule"""
        endpoint = f'{self.base}/toggleRule/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)

    def toggle_rule_log(self, uuid: str, log: int) -> Dict[str, Any]:
        """Toggle logging for NPT rule"""
        return self.client.get(f'{self.base}/toggleRuleLog/{uuid}/{log}')

    def move_rule_before(self, selected_uuid: str, target_uuid: str) -> Dict[str, Any]:
        """Move NPT rule before another"""
        return self.client.get(f'{self.base}/moveRuleBefore/{selected_uuid}/{target_uuid}')


class CategoryController:
    """Category Controller - Firewall rule categories"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/category'

    def search_item(self, add_empty: int = 0) -> Dict[str, Any]:
        """Search categories"""
        return self.client.get(f'{self.base}/searchItem/{add_empty}')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get category details"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new category"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update category"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete category"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get category configuration"""
        return self.client.get(f'{self.base}/get')

    def set(self) -> Dict[str, Any]:
        """Set category configuration"""
        return self.client.post(f'{self.base}/set')


class GroupController:
    """Group Controller - Firewall rule groups"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/group'

    def search_item(self) -> Dict[str, Any]:
        """Search groups"""
        return self.client.get(f'{self.base}/searchItem')

    def get_item(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get group details"""
        endpoint = f'{self.base}/getItem'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new group"""
        return self.client.post(f'{self.base}/addItem', json=data)

    def set_item(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update group"""
        return self.client.post(f'{self.base}/setItem/{uuid}', json=data)

    def del_item(self, uuid: str) -> Dict[str, Any]:
        """Delete group"""
        return self.client.post(f'{self.base}/delItem/{uuid}')

    def get(self) -> Dict[str, Any]:
        """Get group configuration"""
        return self.client.get(f'{self.base}/get')

    def set(self) -> Dict[str, Any]:
        """Set group configuration"""
        return self.client.post(f'{self.base}/set')

    def reconfigure(self) -> Dict[str, Any]:
        """Reconfigure groups"""
        return self.client.post(f'{self.base}/reconfigure')


class AliasUtilController:
    """Alias Util Controller - Runtime alias management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/alias_util'

    def add(self, alias: str) -> Dict[str, Any]:
        """
        Add entry to alias table

        Args:
            alias: Alias name

        Returns:
            Add result
        """
        return self.client.post(f'{self.base}/add/{alias}')

    def aliases(self) -> Dict[str, Any]:
        """
        List all aliases

        Returns:
            List of all aliases
        """
        return self.client.get(f'{self.base}/aliases')

    def delete(self, alias: str) -> Dict[str, Any]:
        """
        Delete alias entry

        Args:
            alias: Alias name

        Returns:
            Delete result
        """
        return self.client.post(f'{self.base}/delete/{alias}')

    def find_references(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Find alias references

        Args:
            data: Search criteria for finding references

        Returns:
            References found
        """
        return self.client.post(f'{self.base}/findReferences', json=data)

    def flush(self, alias: str) -> Dict[str, Any]:
        """
        Flush alias table

        Args:
            alias: Alias name

        Returns:
            Flush result
        """
        return self.client.post(f'{self.base}/flush/{alias}')

    def list(self, alias: str) -> Dict[str, Any]:
        """
        List alias contents

        Args:
            alias: Alias name

        Returns:
            Alias contents
        """
        return self.client.get(f'{self.base}/list/{alias}')

    def update_bogons(self) -> Dict[str, Any]:
        """
        Update bogon database

        Returns:
            Update result
        """
        return self.client.get(f'{self.base}/updateBogons')


class MigrationController:
    """Migration Controller - Legacy rule export"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'firewall/migration'

    def download_rules(self) -> Dict[str, Any]:
        """
        Download legacy rules

        Returns:
            Legacy rules data
        """
        return self.client.get(f'{self.base}/downloadRules')

    def flush(self) -> Dict[str, Any]:
        """
        Flush migration cache

        Returns:
            Flush result
        """
        return self.client.post(f'{self.base}/flush')


class FirewallAPI:
    """Main Firewall API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Firewall API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.filter = FilterController(self.client)
        self.filter_util = FilterUtilController(self.client)
        self.alias = AliasController(self.client)
        self.alias_util = AliasUtilController(self.client)
        self.migration = MigrationController(self.client)
        self.dnat = DNatController(self.client)
        self.source_nat = SourceNatController(self.client)
        self.one_to_one = OneToOneController(self.client)
        self.npt = NptController(self.client)
        self.category = CategoryController(self.client)
        self.group = GroupController(self.client)
