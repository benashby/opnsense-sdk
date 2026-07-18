"""System MCP tools for OPNsense"""

from typing import Any, Dict

from ..client_manager import ClientManager
from ..utils.errors import handle_sdk_error


def register_system_tools(mcp, client_manager: ClientManager):
    """Register all system-related MCP tools"""

    @mcp.tool()
    @handle_sdk_error
    def system_firmware_status() -> Dict[str, Any]:
        """
        Get firmware update status.

        Returns:
            Current firmware version and available updates
        """
        return client_manager.firmware.info.status()

    @mcp.tool()
    @handle_sdk_error
    def system_firmware_check() -> Dict[str, Any]:
        """
        Check for firmware updates.

        Returns:
            Update check results
        """
        return client_manager.firmware.info.check()

    @mcp.tool()
    @handle_sdk_error
    def system_firmware_info() -> Dict[str, Any]:
        """
        Get detailed firmware information.

        Returns:
            Detailed firmware and package information
        """
        return client_manager.firmware.info.info()

    @mcp.tool()
    @handle_sdk_error
    def system_cert_list_user_certs() -> Dict[str, Any]:
        """
        List user certificates (metadata only, no cert content).

        Returns only certificates marked as user certificates (is_user=1).
        Shows description, refid, and CA reference WITHOUT certificate blobs.
        To generate .ovpn files with certificates, use openvpn_generate_client_package().

        Returns:
            Dictionary with 'rows' containing user cert metadata (no cert blobs)
        """
        # Get all certs and filter for user certs
        all_certs = client_manager.trust.cert.search()

        if 'rows' in all_certs:
            # Filter to only user certificates and remove base64 cert/key fields
            user_certs = []
            for cert in all_certs['rows']:
                if cert.get('is_user') == '1':
                    # Only include metadata fields, exclude cert content
                    # NOTE: 'uuid' is what you pass to openvpn_generate_client_package()
                    user_cert_metadata = {
                        'uuid': cert.get('uuid'),  # Use this for API calls!
                        'refid': cert.get('refid'),  # Reference ID (display only)
                        'descr': cert.get('descr'),  # Description/name
                        'caref': cert.get('caref'),  # CA reference
                        'is_user': cert.get('is_user'),
                        'name': cert.get('name'),
                        'valid_from': cert.get('valid_from'),
                        'valid_to': cert.get('valid_to'),
                    }
                    user_certs.append(user_cert_metadata)

            return {'rows': user_certs, 'total': len(user_certs)}

        return {'rows': [], 'total': 0}

    @mcp.tool()
    @handle_sdk_error
    def system_ca_list() -> Dict[str, Any]:
        """
        List all Certificate Authorities (metadata only).

        Returns CA names and identifiers WITHOUT certificate content.

        Returns:
            Dictionary of available CAs (no cert blobs)
        """
        return client_manager.trust.ca.ca_list()
