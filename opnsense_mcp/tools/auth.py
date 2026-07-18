"""Auth MCP tools for OPNsense"""

from typing import Any, Dict, List, Optional

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error, require_uuid


def register_auth_tools(mcp, client_manager: ClientManager):
    """Register all auth-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def auth_list_users(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all users on the OPNsense system.

        Args:
            search_phrase: Optional text to search for in usernames
            limit: Maximum number of users to return

        Returns:
            List of users with username, groups, and status
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.auth.user.search(search_data)

    @mcp.tool()
    @handle_sdk_error
    def auth_get_user(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific user.

        Args:
            uuid: The UUID of the user

        Returns:
            Complete user configuration including groups and privileges
        """
        require_uuid(uuid, "user")
        return client_manager.auth.user.get(uuid)

    @mcp.tool()
    @handle_sdk_error
    def auth_create_user(
        username: str,
        password: str,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
        groups: Optional[List[str]] = None,
        disabled: bool = False,
    ) -> Dict[str, Any]:
        """
        Create a new user account.

        Args:
            username: The username for the new account
            password: The user's password
            full_name: User's full name (optional)
            email: User's email address (optional)
            groups: List of group names to assign (optional)
            disabled: Whether account is disabled (default: False)

        Returns:
            Created user UUID
        """
        user_data = {
            "user": {
                "name": username,
                "password": password,
                "disabled": "1" if disabled else "0",
            }
        }
        if full_name:
            user_data["user"]["descr"] = full_name
        if email:
            user_data["user"]["email"] = email
        if groups:
            user_data["user"]["group"] = ",".join(groups)

        return client_manager.auth.user.add(user_data)

    @mcp.tool()
    @handle_sdk_error
    def auth_update_user(
        uuid: str,
        password: Optional[str] = None,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
        groups: Optional[List[str]] = None,
        disabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing user account.

        Args:
            uuid: The UUID of the user to update
            password: New password (optional)
            full_name: New full name (optional)
            email: New email address (optional)
            groups: New group list (optional)
            disabled: Whether account is disabled (optional)

        Returns:
            Update result
        """
        require_uuid(uuid, "user")
        user_data = {"user": {}}
        if password is not None:
            user_data["user"]["password"] = password
        if full_name is not None:
            user_data["user"]["descr"] = full_name
        if email is not None:
            user_data["user"]["email"] = email
        if groups is not None:
            user_data["user"]["group"] = ",".join(groups)
        if disabled is not None:
            user_data["user"]["disabled"] = "1" if disabled else "0"

        return client_manager.auth.user.set(uuid, user_data)

    @mcp.tool()
    @handle_sdk_error
    def auth_delete_user(uuid: str) -> Dict[str, Any]:
        """
        Delete a user account.

        Args:
            uuid: The UUID of the user to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "user")
        return client_manager.auth.user.delete(uuid)

    @mcp.tool()
    @handle_sdk_error
    def auth_generate_api_key(username: str) -> Dict[str, Any]:
        """
        Generate a new API key for a user.

        Args:
            username: The username to generate a key for

        Returns:
            New API key and secret (save these - secret is shown only once!)
        """
        return client_manager.auth.user.add_api_key(username)

    @mcp.tool()
    @handle_sdk_error
    def auth_delete_api_key(key_id: str) -> Dict[str, Any]:
        """
        Delete/revoke an API key.

        Args:
            key_id: The ID of the API key to delete

        Returns:
            Deletion result
        """
        return client_manager.auth.user.delete_api_key(key_id)

    @mcp.tool()
    @handle_sdk_error
    def auth_list_api_keys() -> Dict[str, Any]:
        """
        List all API keys in the system.

        Returns:
            List of API keys with owner and creation info
        """
        return client_manager.auth.user.search_api_key()

    @mcp.tool()
    @handle_sdk_error
    def auth_list_groups(
        search_phrase: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """
        List all user groups.

        Args:
            search_phrase: Optional text to search for
            limit: Maximum number of groups to return

        Returns:
            List of groups with name and member count
        """
        search_data = {"rowCount": limit}
        if search_phrase:
            search_data["searchPhrase"] = search_phrase
        return client_manager.auth.group.search(search_data)

    @mcp.tool()
    @handle_sdk_error
    def auth_get_group(uuid: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific group.

        Args:
            uuid: The UUID of the group

        Returns:
            Complete group configuration including members
        """
        require_uuid(uuid, "group")
        return client_manager.auth.group.get(uuid)

    @mcp.tool()
    @handle_sdk_error
    def auth_create_group(
        name: str,
        description: Optional[str] = None,
        members: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Create a new user group.

        Args:
            name: Group name
            description: Group description (optional)
            members: List of usernames to include (optional)

        Returns:
            Created group UUID
        """
        group_data = {
            "group": {
                "name": name,
            }
        }
        if description:
            group_data["group"]["description"] = description
        if members:
            group_data["group"]["member"] = ",".join(members)

        return client_manager.auth.group.add(group_data)

    @mcp.tool()
    @handle_sdk_error
    def auth_update_group(
        uuid: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        members: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing group.

        Args:
            uuid: The UUID of the group to update
            name: New group name (optional)
            description: New description (optional)
            members: New member list (optional)

        Returns:
            Update result
        """
        require_uuid(uuid, "group")
        group_data = {"group": {}}
        if name is not None:
            group_data["group"]["name"] = name
        if description is not None:
            group_data["group"]["description"] = description
        if members is not None:
            group_data["group"]["member"] = ",".join(members)

        return client_manager.auth.group.set(uuid, group_data)

    @mcp.tool()
    @handle_sdk_error
    def auth_delete_group(uuid: str) -> Dict[str, Any]:
        """
        Delete a user group.

        Args:
            uuid: The UUID of the group to delete

        Returns:
            Deletion result
        """
        require_uuid(uuid, "group")
        return client_manager.auth.group.delete(uuid)

    @mcp.tool()
    @handle_sdk_error
    def auth_list_privileges() -> Dict[str, Any]:
        """
        List all available system privileges.

        Returns:
            List of privileges that can be assigned to groups
        """
        return client_manager.auth.priv.search()

    @mcp.tool()
    @handle_sdk_error
    def auth_get_privilege(privilege_id: str) -> Dict[str, Any]:
        """
        Get details about a specific privilege.

        Args:
            privilege_id: The privilege identifier

        Returns:
            Privilege details
        """
        return client_manager.auth.priv.get_item(privilege_id)
