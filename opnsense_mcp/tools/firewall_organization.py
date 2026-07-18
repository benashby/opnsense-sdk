"""Firewall Organization MCP tools for OPNsense

Provides rule organization features including:
- Categories for grouping and color-coding rules
- Groups for logical rule organization
"""

from typing import Any, Dict, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_firewall_organization_tools(mcp, client_manager: ClientManager):
    """Register all firewall organization MCP tools"""

    # ========== Category Management ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_list(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List firewall rule categories.

        Categories provide visual organization and color-coding for firewall rules,
        making it easier to manage large rulesets by grouping related rules.

        Args:
            search_phrase: Optional text to search for in categories
            limit: Maximum number of categories to return (default 50)

        Returns:
            List of categories with UUID, name, color, and description

        Example:
            List all categories:
            ```python
            categories = firewall_category_list()
            for cat in categories.get('rows', []):
                print(f"{cat['name']}: {cat['color']}")
            ```
        """
        # Category search uses add_empty parameter (0 = don't add empty option)
        return client_manager.firewall.category.search_item(add_empty=0)

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_get(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific category.

        Args:
            uuid: The UUID of the category

        Returns:
            Complete category configuration including name, color, and description

        Example:
            ```python
            category = firewall_category_get('a1b2c3d4-...')
            print(f"Category: {category['category']['name']}")
            ```
        """
        require_uuid(uuid, "category")
        return client_manager.firewall.category.get_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_add(
        name: str,
        color: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a new firewall rule category.

        Categories help organize firewall rules by providing visual grouping
        and color-coding. Common uses:
        - Separate production vs. staging rules
        - Distinguish security vs. application rules
        - Group rules by department or project

        Args:
            name: Category name (e.g., 'VPN Rules', 'Web Services')
            color: Hex color code (e.g., '#FF5733') or color name (optional)
            description: Category description (optional)

        Returns:
            Created category UUID and status

        Example:
            Create category for VPN rules:
            ```python
            result = firewall_category_add(
                name='VPN Rules',
                color='#0066CC',
                description='All VPN-related firewall rules'
            )
            ```

            Create category for production services:
            ```python
            result = firewall_category_add(
                name='Production',
                color='#FF0000',
                description='Production environment rules'
            )
            ```
        """
        category_data = {
            "category": {
                "name": name,
            }
        }

        if color:
            category_data["category"]["color"] = color

        if description:
            category_data["category"]["description"] = description

        return client_manager.firewall.category.add_item(category_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_update(
        uuid: str,
        name: Optional[str] = None,
        color: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing firewall category.

        Only provided parameters will be updated. Omitted parameters remain unchanged.

        Args:
            uuid: The UUID of the category to update
            name: New category name
            color: New hex color code
            description: New description

        Returns:
            Update result

        Example:
            Change category color:
            ```python
            firewall_category_update(
                uuid='a1b2c3d4-...',
                color='#00FF00'
            )
            ```

            Update name and description:
            ```python
            firewall_category_update(
                uuid='a1b2c3d4-...',
                name='Legacy VPN Rules',
                description='VPN rules for legacy systems'
            )
            ```
        """
        require_uuid(uuid, "category")
        category_data = {"category": {}}

        if name is not None:
            category_data["category"]["name"] = name

        if color is not None:
            category_data["category"]["color"] = color

        if description is not None:
            category_data["category"]["description"] = description

        return client_manager.firewall.category.set_item(uuid, category_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_delete(uuid: str) -> Dict[str, Any]:
        """
        Delete a firewall category.

        Args:
            uuid: The UUID of the category to delete

        Returns:
            Deletion result

        Example:
            ```python
            firewall_category_delete('a1b2c3d4-...')
            ```

        Note:
            Rules using this category will not be deleted, but will lose
            their category assignment.
        """
        require_uuid(uuid, "category")
        return client_manager.firewall.category.del_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_get_settings() -> Dict[str, Any]:
        """
        Get global category configuration settings.

        Returns system-wide category settings and defaults.

        Returns:
            Global category settings

        Example:
            ```python
            settings = firewall_category_get_settings()
            ```
        """
        return client_manager.firewall.category.get()

    @mcp.tool()
    @handle_sdk_error
    def firewall_category_set_settings(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set global category configuration settings.

        Updates system-wide category settings.

        Args:
            data: Category configuration data

        Returns:
            Update result

        Example:
            ```python
            settings = {'category': {'some_setting': 'value'}}
            firewall_category_set_settings(settings)
            ```
        """
        return client_manager.firewall.category.set()

    # ========== Group Management ==========

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_list(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List firewall rule groups.

        Groups provide logical organization of firewall rules, allowing you to
        manage sets of related rules together. Unlike categories (which are for
        visual organization), groups can have functional effects.

        Args:
            search_phrase: Optional text to search for in groups
            limit: Maximum number of groups to return (default 50)

        Returns:
            List of groups with UUID, name, and member rules

        Example:
            List all groups:
            ```python
            groups = firewall_group_list()
            for group in groups.get('rows', []):
                print(f"{group['name']}: {len(group.get('members', []))} rules")
            ```
        """
        return client_manager.firewall.group.search_item()

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_get(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific group.

        Args:
            uuid: The UUID of the group

        Returns:
            Complete group configuration including name, description, and members

        Example:
            ```python
            group = firewall_group_get('a1b2c3d4-...')
            print(f"Group: {group['group']['name']}")
            print(f"Members: {group['group'].get('members', [])}")
            ```
        """
        require_uuid(uuid, "group")
        return client_manager.firewall.group.get_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_add(
        name: str,
        description: Optional[str] = None,
        members: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a new firewall rule group.

        Groups allow logical organization of firewall rules for easier management.
        Common uses:
        - Group all rules for a specific service or application
        - Organize rules by business function
        - Manage rule sets that need to be enabled/disabled together

        Args:
            name: Group name (e.g., 'Web Services', 'Database Access')
            description: Group description (optional)
            members: Comma-separated list of rule UUIDs (optional)

        Returns:
            Created group UUID and status

        Example:
            Create empty group:
            ```python
            result = firewall_group_add(
                name='Database Rules',
                description='All database-related firewall rules'
            )
            ```

            Create group with members:
            ```python
            result = firewall_group_add(
                name='Web Services',
                description='HTTP/HTTPS rules',
                members='uuid1,uuid2,uuid3'
            )
            firewall_group_reconfigure()
            ```
        """
        group_data = {
            "group": {
                "name": name,
            }
        }

        if description:
            group_data["group"]["description"] = description

        if members:
            group_data["group"]["members"] = members

        return client_manager.firewall.group.add_item(group_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_update(
        uuid: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        members: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing firewall rule group.

        Only provided parameters will be updated. Omitted parameters remain unchanged.

        Args:
            uuid: The UUID of the group to update
            name: New group name
            description: New description
            members: New comma-separated list of rule UUIDs

        Returns:
            Update result. Call firewall_group_reconfigure() to activate changes.

        Example:
            Add rules to group:
            ```python
            firewall_group_update(
                uuid='a1b2c3d4-...',
                members='uuid1,uuid2,uuid3,uuid4'
            )
            firewall_group_reconfigure()
            ```

            Update group description:
            ```python
            firewall_group_update(
                uuid='a1b2c3d4-...',
                description='Updated description'
            )
            firewall_group_reconfigure()
            ```
        """
        require_uuid(uuid, "group")
        group_data = {"group": {}}

        if name is not None:
            group_data["group"]["name"] = name

        if description is not None:
            group_data["group"]["description"] = description

        if members is not None:
            group_data["group"]["members"] = members

        return client_manager.firewall.group.set_item(uuid, group_data)

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_delete(uuid: str) -> Dict[str, Any]:
        """
        Delete a firewall rule group.

        Args:
            uuid: The UUID of the group to delete

        Returns:
            Deletion result. Call firewall_group_reconfigure() to activate changes.

        Example:
            ```python
            firewall_group_delete('a1b2c3d4-...')
            firewall_group_reconfigure()
            ```

        Note:
            Rules that were members of this group will not be deleted, but will
            lose their group membership.
        """
        require_uuid(uuid, "group")
        return client_manager.firewall.group.del_item(uuid)

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_get_settings() -> Dict[str, Any]:
        """
        Get global group configuration settings.

        Returns system-wide group settings and defaults.

        Returns:
            Global group settings

        Example:
            ```python
            settings = firewall_group_get_settings()
            ```
        """
        return client_manager.firewall.group.get()

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_set_settings(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set global group configuration settings.

        Updates system-wide group settings.

        Args:
            data: Group configuration data

        Returns:
            Update result

        Example:
            ```python
            settings = {'group': {'some_setting': 'value'}}
            firewall_group_set_settings(settings)
            ```
        """
        return client_manager.firewall.group.set()

    @mcp.tool()
    @handle_sdk_error
    def firewall_group_reconfigure() -> Dict[str, Any]:
        """
        Reconfigure/reload all firewall groups.

        Call this after modifying groups for changes to take effect. This is
        separate from firewall_apply() and specifically reloads group configurations.

        Returns:
            Reconfigure result

        Example:
            Apply group changes:
            ```python
            # After creating or modifying groups
            firewall_group_add(name='New Group')
            firewall_group_reconfigure()
            ```

            Bulk group updates:
            ```python
            # Create multiple groups
            firewall_group_add(name='Group 1')
            firewall_group_add(name='Group 2')
            firewall_group_add(name='Group 3')

            # Reconfigure once at the end
            firewall_group_reconfigure()
            ```
        """
        return client_manager.firewall.group.reconfigure()
