"""OpenVPN Client Package Generator

This module creates professional OpenVPN client packages following best practices:
- Separate certificate files (ca.crt, client.crt, client.key)
- client.ovpn configuration referencing external files
- README with connection instructions
- Everything packaged in a .zip archive
"""

import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .openvpn import OpenVPNAPI
    from .trust import TrustAPI


class OVPNPackagerError(Exception):
    """Raised when package generation fails"""
    pass


class OVPNPackager:
    """Creates professional OpenVPN client packages"""

    def __init__(self, openvpn_api: 'OpenVPNAPI', trust_api: 'TrustAPI'):
        """
        Initialize OVPN packager

        Args:
            openvpn_api: OpenVPNAPI instance
            trust_api: TrustAPI instance
        """
        self.openvpn = openvpn_api
        self.trust = trust_api

    def create_client_package(
        self,
        instance_uuid: str,
        cert_uuid: str,
        server_address: str,
        client_name: Optional[str] = None,
        redirect_gateway: bool = False,
        dns_servers: Optional[list] = None,
        block_outside_dns: bool = False,
        custom_routes: Optional[list] = None,
        compression: Optional[str] = None
    ) -> str:
        """
        Generate complete OpenVPN client package as a zip file

        Args:
            instance_uuid: OpenVPN instance UUID
            cert_uuid: Client certificate UUID
            server_address: Server IP/hostname to use in configuration
            client_name: Optional friendly name for client (defaults to username)
            redirect_gateway: Force all traffic through VPN (default: False)
            dns_servers: List of DNS server IPs to use (default: use server's DNS)
            block_outside_dns: Block DNS leaks on Windows (default: False)
            custom_routes: List of additional routes to push (format: "10.0.0.0/24")
            compression: Override compression setting ("lzo", "lz4", or None)

        Returns:
            Full path to generated .zip file in /tmp/opnsense-vpn-*/

        Raises:
            OVPNPackagerError: If package generation fails
        """
        # Gather all components
        components = self._gather_components(instance_uuid, cert_uuid, server_address)

        # Add client-specific overrides
        components['client_overrides'] = {
            'redirect_gateway': redirect_gateway,
            'dns_servers': dns_servers or [],
            'block_outside_dns': block_outside_dns,
            'custom_routes': custom_routes or [],
            'compression': compression
        }

        # Determine client name (ensure it's always a string)
        final_client_name: str = client_name if client_name else components.get('username', 'client')

        # Create temporary directory structure
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        temp_base = Path(tempfile.gettempdir())
        package_dir_name = f"opnsense-vpn-{final_client_name}-{timestamp}"
        package_dir = temp_base / package_dir_name
        package_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Write certificate files
            self._write_certificate_files(package_dir, components)

            # Write OpenVPN config
            self._write_ovpn_config(package_dir, components)

            # Write README
            self._write_readme(package_dir, components, final_client_name)

            # Create zip archive
            zip_path = temp_base / f"{package_dir_name}.zip"
            self._create_zip_archive(package_dir, zip_path)

            return str(zip_path)

        except Exception as e:
            raise OVPNPackagerError(f"Failed to create client package: {e}")

    def _gather_components(
        self,
        instance_uuid: str,
        cert_uuid: str,
        server_address: str
    ) -> Dict[str, Any]:
        """
        Gather all required components from OPNsense APIs

        Args:
            instance_uuid: OpenVPN instance UUID
            cert_uuid: Client certificate UUID
            server_address: Server address

        Returns:
            Dictionary containing all components

        Raises:
            OVPNPackagerError: If any component cannot be retrieved
        """
        components = {'server_address': server_address}

        try:
            # Get instance configuration
            instance_data = self.openvpn.instances.get(instance_uuid)
            if not instance_data or 'instance' not in instance_data:
                raise OVPNPackagerError(f"Instance {instance_uuid} not found")
            components['instance'] = instance_data['instance']

        except Exception as e:
            raise OVPNPackagerError(f"Failed to get instance configuration: {e}")

        try:
            # Get client certificate and private key (use .get() not .raw_dump())
            cert_response = self.trust.cert.get(cert_uuid)
            if not cert_response or 'cert' not in cert_response:
                raise OVPNPackagerError(f"Certificate {cert_uuid} not found")

            cert_data = cert_response['cert']
            components['cert_raw'] = cert_data
            components['cert_desc'] = cert_data.get('descr', 'client')
            components['username'] = cert_data.get('descr', 'client').lower().replace(' ', '-')

        except OVPNPackagerError:
            raise
        except Exception as e:
            raise OVPNPackagerError(f"Failed to get client certificate: {e}")

        try:
            # Get CA certificate
            ca_field = components['instance'].get('ca')
            if not ca_field:
                raise OVPNPackagerError("Instance does not have a CA configured")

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
                raise OVPNPackagerError("No CA selected in instance configuration")

            # Convert refid to UUID by searching CAs
            ca_search = self.trust.ca.search()
            ca_uuid = None
            if ca_search and 'rows' in ca_search:
                for ca in ca_search['rows']:
                    if ca.get('refid') == ca_refid or ca.get('uuid') == ca_refid:
                        ca_uuid = ca.get('uuid')
                        break

            if not ca_uuid:
                raise OVPNPackagerError(f"CA with refid {ca_refid} not found")

            # Get CA certificate (use .get() not .raw_dump())
            ca_response = self.trust.ca.get(ca_uuid)
            if not ca_response or 'ca' not in ca_response:
                raise OVPNPackagerError(f"CA certificate {ca_uuid} not found")

            ca_data = ca_response['ca']
            components['ca_raw'] = ca_data

        except OVPNPackagerError:
            raise
        except Exception as e:
            raise OVPNPackagerError(f"Failed to get CA certificate: {e}")

        try:
            # Get TLS auth/crypt key if enabled
            # The tls_key field is a dict with UUIDs as keys and selected:1 for active one
            tls_key_field = components['instance'].get('tls_key', {})
            tls_key_uuid = None

            # Find the selected TLS key
            if isinstance(tls_key_field, dict):
                for uuid, info in tls_key_field.items():
                    if isinstance(info, dict) and info.get('selected') == 1 and uuid:
                        tls_key_uuid = uuid
                        break

            if tls_key_uuid:
                # Get the actual TLS key content
                key_data = self.openvpn.instances.get_static_key(tls_key_uuid)
                if key_data and 'statickey' in key_data:
                    # Note: API returns 'statickey' not 'static_key'
                    static_key = key_data['statickey']
                    components['tls_key'] = static_key.get('key')

                    # Determine the mode (auth or crypt)
                    mode_field = static_key.get('mode', {})
                    if isinstance(mode_field, dict):
                        for mode_name, mode_info in mode_field.items():
                            if isinstance(mode_info, dict) and mode_info.get('selected') == 1:
                                components['tls_mode'] = mode_name
                                break

        except Exception as e:
            # TLS key is optional, but log the error for debugging
            import sys
            print(f"Warning: Could not extract TLS key: {e}", file=sys.stderr)

        # Extract server settings
        components['server_port'] = components['instance'].get('port', '1194')

        # Protocol field is a dict with selected value
        proto_field = components['instance'].get('proto', {})
        protocol = 'udp'
        if isinstance(proto_field, dict):
            for proto_name, proto_info in proto_field.items():
                if isinstance(proto_info, dict) and proto_info.get('selected') == 1:
                    # Extract base protocol (udp4/udp6 -> udp, tcp4/tcp6 -> tcp)
                    protocol = proto_name.replace('4', '').replace('6', '')
                    break
        components['protocol'] = protocol

        return components

    def _write_certificate_files(self, package_dir: Path, components: Dict[str, Any]):
        """Write certificate files to package directory"""

        # Write CA certificate
        ca_pem = self._extract_pem_content(components['ca_raw'], 'CERTIFICATE')
        (package_dir / 'ca.crt').write_text(ca_pem)

        # Write client certificate
        cert_pem = self._extract_pem_content(components['cert_raw'], 'CERTIFICATE')
        (package_dir / 'client.crt').write_text(cert_pem)

        # Write client private key
        key_pem = self._extract_pem_content(components['cert_raw'], 'PRIVATE KEY')
        (package_dir / 'client.key').write_text(key_pem)

        # Write TLS key if present
        if components.get('tls_key'):
            (package_dir / 'ta.key').write_text(components['tls_key'])

    def _write_ovpn_config(self, package_dir: Path, components: Dict[str, Any]):
        """Write OpenVPN configuration file with external certificate references"""

        instance = components['instance']

        config_lines = [
            "# OpenVPN Client Configuration",
            "# Generated by OPNsense",
            "",
            "client",
            "dev tun",
            f"proto {components['protocol']}",
            f"remote {components['server_address']} {components['server_port']}",
            "resolv-retry infinite",
            "nobind",
            "persist-key",
            "persist-tun",
            "",
            "# Certificates and keys",
            "ca ca.crt",
            "cert client.crt",
            "key client.key",
        ]

        # Add TLS auth/crypt
        if components.get('tls_mode'):
            if components['tls_mode'] == 'auth':
                config_lines.extend([
                    "",
                    "# TLS authentication",
                    "tls-auth ta.key 1"
                ])
            else:
                config_lines.extend([
                    "",
                    "# TLS encryption",
                    "tls-crypt ta.key"
                ])

        # Add cipher if configured (data-ciphers-fallback)
        crypto_field = instance.get('data-ciphers-fallback', {})
        if isinstance(crypto_field, dict):
            for cipher, info in crypto_field.items():
                if isinstance(info, dict) and info.get('selected') == 1 and cipher:
                    config_lines.extend([
                        "",
                        "# Encryption",
                        f"cipher {cipher}"
                    ])
                    break
        elif crypto_field:  # String value
            config_lines.extend([
                "",
                "# Encryption",
                f"cipher {crypto_field}"
            ])

        # Add digest/auth if configured
        auth_field = instance.get('auth', {})
        if isinstance(auth_field, dict):
            for digest, info in auth_field.items():
                if isinstance(info, dict) and info.get('selected') == 1 and digest:
                    config_lines.append(f"auth {digest}")
                    break
        elif auth_field:  # String value
            config_lines.append(f"auth {auth_field}")

        # Add compression - check for client override first
        client_overrides = components.get('client_overrides', {})
        override_compression = client_overrides.get('compression')

        if override_compression:
            if override_compression == 'lzo':
                config_lines.extend([
                    "",
                    "# Compression (client override)",
                    "comp-lzo"
                ])
            elif override_compression == 'lz4':
                config_lines.extend([
                    "",
                    "# Compression (client override)",
                    "compress lz4"
                ])
        elif instance.get('compression'):
            comp = instance['compression']
            if comp == 'yes':
                config_lines.extend([
                    "",
                    "# Compression",
                    "comp-lzo"
                ])
            elif comp and comp != 'no':
                config_lines.extend([
                    "",
                    "# Compression",
                    f"compress {comp}"
                ])

        # Add client-specific configuration overrides
        if client_overrides:
            # Redirect gateway (force all traffic through VPN)
            if client_overrides.get('redirect_gateway'):
                config_lines.extend([
                    "",
                    "# Force all traffic through VPN",
                    "redirect-gateway def1"
                ])

            # DNS servers
            dns_servers = client_overrides.get('dns_servers', [])
            if dns_servers:
                config_lines.append("")
                config_lines.append("# DNS Servers")
                for dns in dns_servers:
                    config_lines.append(f"dhcp-option DNS {dns}")

            # Block outside DNS (Windows)
            if client_overrides.get('block_outside_dns'):
                config_lines.append("block-outside-dns")

            # Custom routes
            custom_routes = client_overrides.get('custom_routes', [])
            if custom_routes:
                config_lines.append("")
                config_lines.append("# Custom Routes")
                for route in custom_routes:
                    # Format: "10.0.0.0/24" -> "route 10.0.0.0 255.255.255.0"
                    if '/' in route:
                        network, bits = route.split('/')
                        # Simple CIDR to netmask conversion for common cases
                        netmask_map = {
                            '8': '255.0.0.0',
                            '16': '255.255.0.0',
                            '24': '255.255.255.0',
                            '32': '255.255.255.255'
                        }
                        netmask = netmask_map.get(bits, '255.255.255.0')
                        config_lines.append(f"route {network} {netmask}")
                    else:
                        config_lines.append(f"route {route} 255.255.255.0")

        config_lines.extend([
            "",
            "# Logging",
            "verb 3"
        ])

        (package_dir / 'client.ovpn').write_text("\n".join(config_lines) + "\n")

    def _write_readme(self, package_dir: Path, components: Dict[str, Any], client_name: str):
        """Write README with connection instructions"""

        instance = components['instance']
        username = components.get('username', 'N/A')
        cert_desc = components.get('cert_desc', 'N/A')

        readme_content = f"""OpenVPN Client Configuration Package
=====================================

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Client: {client_name}
Username: {username}
Certificate: {cert_desc}

Server Details
--------------
Address: {components['server_address']}
Port: {components['server_port']}
Protocol: {components['protocol'].upper()}
Cipher: {instance.get('crypto', 'default')}
Auth: {instance.get('digest', 'default')}

Package Contents
----------------
- client.ovpn       Main OpenVPN configuration file
- ca.crt            Certificate Authority certificate
- client.crt        Client certificate
- client.key        Client private key (keep this secure!)
"""

        if components.get('tls_mode'):
            readme_content += "- ta.key            TLS authentication key\n"

        readme_content += """
Connection Instructions
-----------------------

Windows:
1. Install OpenVPN GUI from https://openvpn.net/community-downloads/
2. Copy all files to C:\\Program Files\\OpenVPN\\config\\
3. Right-click OpenVPN GUI in system tray
4. Select "Connect"

macOS:
1. Install Tunnelblick from https://tunnelblick.net/
2. Double-click client.ovpn to import
3. Click "Connect" in Tunnelblick menu

Linux:
1. Install OpenVPN: sudo apt install openvpn (Debian/Ubuntu)
2. Navigate to this directory
3. Run: sudo openvpn --config client.ovpn

iOS/Android:
1. Install OpenVPN Connect app
2. Transfer client.ovpn and certificate files to device
3. Import client.ovpn in the app

Command Line (any OS):
  openvpn --config client.ovpn

Security Notes
--------------
- Keep client.key and ta.key files secure and private
- Do not share these files with anyone
- If compromised, revoke the certificate immediately in OPNsense

Support
-------
For issues, check OPNsense firewall logs and OpenVPN server status.
"""

        (package_dir / 'README.txt').write_text(readme_content)

    def _create_zip_archive(self, package_dir: Path, zip_path: Path):
        """Create zip archive of package directory"""

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in package_dir.iterdir():
                if file_path.is_file():
                    zipf.write(file_path, file_path.name)

    def _extract_pem_content(self, data: Dict[str, Any], marker: str) -> str:
        """
        Extract PEM content from API response

        Args:
            data: API response dictionary
            marker: PEM marker type ('CERTIFICATE', 'PRIVATE KEY', etc.)

        Returns:
            PEM content as string

        Raises:
            OVPNPackagerError: If PEM content cannot be extracted
        """
        import base64

        pem_text = None

        # Handle cert/CA response from .get() method
        if marker == 'CERTIFICATE':
            # Try payload field first (already decoded)
            if 'crt_payload' in data and data['crt_payload']:
                pem_text = data['crt_payload']
            # Try base64-encoded field
            elif 'crt' in data and data['crt']:
                try:
                    pem_text = base64.b64decode(data['crt']).decode('utf-8')
                except:
                    pass

        elif marker == 'PRIVATE KEY':
            # Try payload field first (already decoded)
            if 'prv_payload' in data and data['prv_payload']:
                pem_text = data['prv_payload']
            # Try base64-encoded field
            elif 'prv' in data and data['prv']:
                try:
                    pem_text = base64.b64decode(data['prv']).decode('utf-8')
                except:
                    pass

        if not pem_text:
            raise OVPNPackagerError(f"Could not find {marker} in response data")

        # Verify PEM format
        begin_marker = f"-----BEGIN {marker}-----"
        end_marker = f"-----END {marker}-----"

        if begin_marker in pem_text and end_marker in pem_text:
            start = pem_text.find(begin_marker)
            end = pem_text.find(end_marker) + len(end_marker)
            return pem_text[start:end]

        raise OVPNPackagerError(f"Invalid PEM format for {marker}")
