"""OpenVPN .ovpn Configuration File Generator

This module provides business logic for generating complete OpenVPN client
configuration files (.ovpn) by orchestrating multiple API calls to gather
all required components.
"""

from typing import Dict, Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .openvpn import OpenVPNAPI
    from .trust import TrustAPI
    from .interfaces import InterfacesAPI


class OVPNGenerationError(Exception):
    """Raised when .ovpn file generation fails"""
    pass


class OVPNGenerator:
    """Orchestrates multiple API calls to build .ovpn files"""

    def __init__(
        self,
        openvpn_api: 'OpenVPNAPI',
        trust_api: 'TrustAPI',
        interfaces_api: Optional['InterfacesAPI'] = None
    ):
        """
        Initialize OVPN generator

        Args:
            openvpn_api: OpenVPNAPI instance
            trust_api: TrustAPI instance
            interfaces_api: Optional InterfacesAPI for auto-detecting server IP
        """
        self.openvpn = openvpn_api
        self.trust = trust_api
        self.interfaces = interfaces_api

    def generate_client_config(
        self,
        instance_uuid: str,
        cert_uuid: str,
        server_address: Optional[str] = None,
        template: str = 'default'
    ) -> str:
        """
        Generate complete .ovpn file for a client

        Args:
            instance_uuid: OpenVPN instance UUID
            cert_uuid: Client certificate UUID
            server_address: Server IP/hostname (auto-detected if interfaces_api provided)
            template: 'default', 'minimal', or 'verbose'

        Returns:
            Complete .ovpn file content as string

        Raises:
            OVPNGenerationError: If generation fails
        """
        # Gather all required components
        components = self._gather_components(instance_uuid, cert_uuid, server_address)

        # Build configuration using specified template
        return self._build_config(components, template)

    def _gather_components(
        self,
        instance_uuid: str,
        cert_uuid: str,
        server_address: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Orchestrates API calls to gather all required components

        Args:
            instance_uuid: OpenVPN instance UUID
            cert_uuid: Client certificate UUID
            server_address: Optional server address override

        Returns:
            Dictionary containing all components needed for .ovpn generation

        Raises:
            OVPNGenerationError: If any component cannot be retrieved
        """
        components = {}

        try:
            # Get instance configuration
            instance_data = self.openvpn.instances.get(instance_uuid)
            if not instance_data or 'instance' not in instance_data:
                raise OVPNGenerationError(f"Instance {instance_uuid} not found")
            components['instance'] = instance_data['instance']

        except Exception as e:
            raise OVPNGenerationError(f"Failed to get instance configuration: {e}")

        try:
            # Get client certificate and private key PEM
            cert_data = self.trust.cert.raw_dump(cert_uuid)
            if not cert_data:
                raise OVPNGenerationError(f"Certificate {cert_uuid} not found")
            components['cert'] = cert_data

        except Exception as e:
            raise OVPNGenerationError(f"Failed to get client certificate: {e}")

        try:
            # Get CA certificate from instance
            ca_field = components['instance'].get('ca')
            if not ca_field:
                raise OVPNGenerationError("Instance does not have a CA configured")

            # Handle both formats: string refid/UUID or dict with selected option
            ca_refid = None
            if isinstance(ca_field, dict):
                # Find the selected CA in the options dict
                for refid, info in ca_field.items():
                    if isinstance(info, dict) and info.get('selected') == 1:
                        ca_refid = refid
                        break
            else:
                # Direct refid/UUID string
                ca_refid = ca_field

            if not ca_refid:
                raise OVPNGenerationError("No CA selected in instance configuration")

            # Convert refid to UUID by searching CAs
            ca_search = self.trust.ca.search()
            ca_uuid = None
            if ca_search and 'rows' in ca_search:
                for ca in ca_search['rows']:
                    if ca.get('refid') == ca_refid or ca.get('uuid') == ca_refid:
                        ca_uuid = ca.get('uuid')
                        break

            if not ca_uuid:
                raise OVPNGenerationError(f"CA with refid {ca_refid} not found")

            ca_data = self.trust.ca.raw_dump(ca_uuid)
            if not ca_data:
                raise OVPNGenerationError(f"CA certificate {ca_uuid} not found")
            components['ca'] = ca_data

        except OVPNGenerationError:
            raise
        except Exception as e:
            raise OVPNGenerationError(f"Failed to get CA certificate: {e}")

        try:
            # Get TLS auth/crypt key if enabled
            tls_mode = components['instance'].get('tls')
            if tls_mode and tls_mode in ['auth', 'crypt']:
                tls_key = components['instance'].get('tls_key')
                if tls_key:
                    # Get static key content by UUID
                    key_data = self.openvpn.instances.get_static_key(tls_key)
                    if key_data and 'static_key' in key_data:
                        components['tls_key'] = key_data['static_key'].get('key')
                        components['tls_mode'] = tls_mode

        except Exception as e:
            # TLS key is optional, log but don't fail
            pass

        # Get server address
        if server_address:
            components['server_address'] = server_address
        elif self.interfaces:
            try:
                components['server_address'] = self._get_wan_ip()
            except Exception as e:
                raise OVPNGenerationError(
                    f"Failed to auto-detect server address: {e}. "
                    "Please provide server_address parameter."
                )
        else:
            raise OVPNGenerationError(
                "server_address parameter required when interfaces_api not provided"
            )

        # Get server port and protocol
        components['server_port'] = components['instance'].get('local_port', '1194')
        components['protocol'] = components['instance'].get('protocol', 'udp')

        return components

    def _get_wan_ip(self) -> str:
        """
        Auto-detect public IP from WAN interface

        Returns:
            WAN IP address

        Raises:
            OVPNGenerationError: If WAN IP cannot be detected
        """
        if not self.interfaces:
            raise OVPNGenerationError("InterfacesAPI not provided")

        try:
            # Get interface overview
            interfaces_data = self.interfaces.overview.get_interface()

            if not interfaces_data or 'rows' not in interfaces_data:
                raise OVPNGenerationError("No interfaces found")

            # Look for WAN interface
            for interface in interfaces_data['rows']:
                if interface.get('identifier', '').lower() == 'wan':
                    ipv4 = interface.get('addr4')
                    if ipv4:
                        # Extract IP from potential CIDR notation
                        return ipv4.split('/')[0]

            raise OVPNGenerationError("WAN interface not found or has no IPv4 address")

        except Exception as e:
            raise OVPNGenerationError(f"Failed to detect WAN IP: {e}")

    def _build_config(self, components: Dict[str, Any], template: str) -> str:
        """
        Template dispatcher for building configuration

        Args:
            components: Dictionary of gathered components
            template: 'default', 'minimal', or 'verbose'

        Returns:
            Complete .ovpn configuration string

        Raises:
            OVPNGenerationError: If template is invalid
        """
        if template == 'default':
            return self._build_default_config(components)
        elif template == 'minimal':
            return self._build_minimal_config(components)
        elif template == 'verbose':
            return self._build_verbose_config(components)
        else:
            raise OVPNGenerationError(
                f"Invalid template '{template}'. Use 'default', 'minimal', or 'verbose'."
            )

    def _build_default_config(self, components: Dict[str, Any]) -> str:
        """
        Build standard OpenVPN config with embedded certificates

        Args:
            components: Dictionary of gathered components

        Returns:
            Complete .ovpn configuration string
        """
        instance = components['instance']
        cert_data = components['cert']
        ca_data = components['ca']

        # Start building config
        config_lines = [
            "client",
            "dev tun",
            f"proto {components['protocol']}",
            f"remote {components['server_address']} {components['server_port']}",
            "resolv-retry infinite",
            "nobind",
            "persist-key",
            "persist-tun",
        ]

        # Add cipher if configured
        if instance.get('crypto'):
            config_lines.append(f"cipher {instance['crypto']}")

        # Add digest/auth if configured
        if instance.get('digest'):
            config_lines.append(f"auth {instance['digest']}")

        # Add compression if enabled
        if instance.get('compression'):
            comp = instance['compression']
            if comp == 'yes':
                config_lines.append("comp-lzo")
            elif comp and comp != 'no':
                config_lines.append(f"compress {comp}")

        # Add verb level
        config_lines.append("verb 3")

        # Add TLS configuration
        if components.get('tls_mode') and components.get('tls_key'):
            if components['tls_mode'] == 'auth':
                config_lines.append("key-direction 1")
            config_lines.append("")

        # Add embedded certificates
        config_lines.extend([
            "",
            "<ca>",
            self._extract_pem_content(ca_data, 'CERTIFICATE'),
            "</ca>",
            "",
            "<cert>",
            self._extract_pem_content(cert_data, 'CERTIFICATE'),
            "</cert>",
            "",
            "<key>",
            self._extract_pem_content(cert_data, 'PRIVATE KEY'),
            "</key>",
        ])

        # Add TLS key if present
        if components.get('tls_mode') and components.get('tls_key'):
            tls_directive = 'tls-auth' if components['tls_mode'] == 'auth' else 'tls-crypt'
            config_lines.extend([
                "",
                f"<{tls_directive}>",
                components['tls_key'].strip(),
                f"</{tls_directive}>",
            ])

        return "\n".join(config_lines) + "\n"

    def _build_minimal_config(self, components: Dict[str, Any]) -> str:
        """
        Build bare minimum OpenVPN configuration

        Args:
            components: Dictionary of gathered components

        Returns:
            Minimal .ovpn configuration string
        """
        cert_data = components['cert']
        ca_data = components['ca']

        config_lines = [
            "client",
            "dev tun",
            f"proto {components['protocol']}",
            f"remote {components['server_address']} {components['server_port']}",
            "nobind",
            "",
            "<ca>",
            self._extract_pem_content(ca_data, 'CERTIFICATE'),
            "</ca>",
            "",
            "<cert>",
            self._extract_pem_content(cert_data, 'CERTIFICATE'),
            "</cert>",
            "",
            "<key>",
            self._extract_pem_content(cert_data, 'PRIVATE KEY'),
            "</key>",
        ]

        return "\n".join(config_lines) + "\n"

    def _build_verbose_config(self, components: Dict[str, Any]) -> str:
        """
        Build detailed config with comments and explanations

        Args:
            components: Dictionary of gathered components

        Returns:
            Verbose .ovpn configuration string with comments
        """
        instance = components['instance']
        cert_data = components['cert']
        ca_data = components['ca']

        config_lines = [
            "# OpenVPN Client Configuration",
            "# Generated by OPNsense SDK",
            "",
            "# Specify that this is a client",
            "client",
            "",
            "# Use a routed IP tunnel",
            "dev tun",
            "",
            f"# Protocol and server details",
            f"proto {components['protocol']}",
            f"remote {components['server_address']} {components['server_port']}",
            "",
            "# Keep trying indefinitely to resolve host",
            "resolv-retry infinite",
            "",
            "# Don't bind to a specific local port",
            "nobind",
            "",
            "# Preserve state across restarts",
            "persist-key",
            "persist-tun",
        ]

        # Add cipher if configured
        if instance.get('crypto'):
            config_lines.extend([
                "",
                "# Data channel encryption cipher",
                f"cipher {instance['crypto']}"
            ])

        # Add digest/auth if configured
        if instance.get('digest'):
            config_lines.extend([
                "",
                "# HMAC authentication algorithm",
                f"auth {instance['digest']}"
            ])

        # Add compression if enabled
        if instance.get('compression'):
            comp = instance['compression']
            if comp == 'yes':
                config_lines.extend([
                    "",
                    "# Enable LZO compression",
                    "comp-lzo"
                ])
            elif comp and comp != 'no':
                config_lines.extend([
                    "",
                    f"# Enable {comp} compression",
                    f"compress {comp}"
                ])

        # Add verbosity
        config_lines.extend([
            "",
            "# Logging verbosity level",
            "verb 3"
        ])

        # Add TLS direction
        if components.get('tls_mode') == 'auth':
            config_lines.extend([
                "",
                "# TLS authentication key direction",
                "key-direction 1"
            ])

        # Add certificates
        config_lines.extend([
            "",
            "# Certificate Authority certificate",
            "<ca>",
            self._extract_pem_content(ca_data, 'CERTIFICATE'),
            "</ca>",
            "",
            "# Client certificate",
            "<cert>",
            self._extract_pem_content(cert_data, 'CERTIFICATE'),
            "</cert>",
            "",
            "# Client private key",
            "<key>",
            self._extract_pem_content(cert_data, 'PRIVATE KEY'),
            "</key>",
        ])

        # Add TLS key if present
        if components.get('tls_mode') and components.get('tls_key'):
            tls_directive = 'tls-auth' if components['tls_mode'] == 'auth' else 'tls-crypt'
            tls_desc = "TLS authentication" if components['tls_mode'] == 'auth' else "TLS encryption"
            config_lines.extend([
                "",
                f"# {tls_desc} key",
                f"<{tls_directive}>",
                components['tls_key'].strip(),
                f"</{tls_directive}>",
            ])

        return "\n".join(config_lines) + "\n"

    def _extract_pem_content(self, data: Dict[str, Any], marker: str) -> str:
        """
        Extract PEM content from API response

        Args:
            data: API response dictionary
            marker: PEM marker type ('CERTIFICATE', 'PRIVATE KEY', etc.)

        Returns:
            PEM content as string

        Raises:
            OVPNGenerationError: If PEM content cannot be extracted
        """
        # Try different possible response structures
        if 'content' in data:
            pem_text = data['content']
        elif 'cert' in data:
            pem_text = data['cert']
        elif 'key' in data:
            pem_text = data['key']
        elif 'ca' in data:
            pem_text = data['ca']
        else:
            # Assume the entire response is the PEM text
            pem_text = str(data)

        # Extract content between markers
        begin_marker = f"-----BEGIN {marker}-----"
        end_marker = f"-----END {marker}-----"

        if begin_marker in pem_text and end_marker in pem_text:
            start = pem_text.find(begin_marker)
            end = pem_text.find(end_marker) + len(end_marker)
            return pem_text[start:end]

        raise OVPNGenerationError(f"Could not find PEM {marker} in response")

    def list_available_certificates(self, instance_uuid: str) -> list:
        """
        Helper to find compatible certificates for an instance

        Args:
            instance_uuid: OpenVPN instance UUID

        Returns:
            List of certificate dictionaries with user information

        Raises:
            OVPNGenerationError: If certificates cannot be listed
        """
        try:
            # Get instance to find CA
            instance_data = self.openvpn.instances.get(instance_uuid)
            if not instance_data or 'instance' not in instance_data:
                raise OVPNGenerationError(f"Instance {instance_uuid} not found")

            instance_ca = instance_data['instance'].get('ca')

            # Get all certificates and filter for user certs
            certs_data = self.trust.cert.search()
            if not certs_data or 'rows' not in certs_data:
                return []

            # Filter for user certificates matching the instance CA
            compatible_certs = []
            for cert in certs_data['rows']:
                # Only include user certificates (is_user == '1')
                if cert.get('is_user') != '1':
                    continue

                # If instance has a CA, only include matching certs
                if instance_ca and cert.get('caref') != instance_ca:
                    continue

                compatible_certs.append({
                    'uuid': cert.get('refid'),
                    'descr': cert.get('descr'),
                    'caref': cert.get('caref'),
                    'name': cert.get('name')
                })

            return compatible_certs

        except Exception as e:
            raise OVPNGenerationError(f"Failed to list certificates: {e}")
