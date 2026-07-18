#!/usr/bin/env python3
"""
Example: Complete OpenVPN Client Package Generator

This comprehensive example demonstrates:
- Discovery of OpenVPN instances, certificates, and network interfaces
- Automatic selection when only one option exists
- Interactive selection when multiple options exist
- Generation of professional client packages with separate certificate files
- Package validation and verification

The package includes:
- client.ovpn (configuration with external file references)
- ca.crt (Certificate Authority certificate)
- client.crt (Client certificate)
- client.key (Client private key)
- README.txt (Platform-specific connection instructions)

Usage:
    export OPNSENSE_HOST='https://opnsense.example.com'
    export OPNSENSE_API_KEY='your-api-key'
    export OPNSENSE_API_SECRET='your-api-secret'
    export OPNSENSE_VERIFY_SSL='false'  # Optional, defaults to true

    python examples/generate_client_package_complete.py
"""

import os
import sys
import zipfile
from datetime import datetime
from opnsense_client import OpenVPNAPI, TrustAPI, InterfacesAPI
from opnsense_client.ovpn_packager import OVPNPackager


def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def discover_instances(openvpn_api: OpenVPNAPI):
    """Step 1: Discover OpenVPN server instances."""
    print_section("STEP 1: Discover OpenVPN Instances")

    result = openvpn_api.instances.search()
    instances = result.get('rows', [])

    print(f"Found {len(instances)} OpenVPN instance(s):\n")

    for i, inst in enumerate(instances, 1):
        print(f"{i}. {inst.get('description', 'N/A')}")
        print(f"   UUID: {inst.get('uuid', 'N/A')}")
        print(f"   Role: {inst.get('role', 'N/A')}")
        print(f"   Protocol: {inst.get('proto', 'N/A')}")
        print(f"   Port: {inst.get('local_port', 'N/A')}")
        print(f"   Enabled: {inst.get('enabled', 'N/A')}")
        print()

    return instances


def discover_certificates(trust_api: TrustAPI):
    """Step 2: List user certificates."""
    print_section("STEP 2: Discover User Certificates")

    result = trust_api.cert.search()

    # Filter for user certificates (is_user == '1')
    all_certs = result.get('rows', [])
    certs = [cert for cert in all_certs if cert.get('is_user') == '1']

    print(f"Found {len(certs)} user certificate(s):\n")

    for i, cert in enumerate(certs, 1):
        print(f"{i}. {cert.get('descr', 'N/A')}")
        print(f"   UUID: {cert.get('uuid', 'N/A')}")
        print(f"   CA: {cert.get('caref', 'N/A')}")
        print(f"   Valid: {cert.get('valid_from', 'N/A')} to {cert.get('valid_to', 'N/A')}")
        print()

    return certs


def discover_interfaces(interfaces_api: InterfacesAPI):
    """Step 3: List server IP addresses."""
    print_section("STEP 3: Discover Server IP Addresses")

    result = interfaces_api.overview.interfaces_info(details=True)
    interfaces = result.get('rows', [])
    ip_addresses = []

    print(f"Found {len(interfaces)} network interface(s):\n")

    for iface_data in interfaces:
        iface_id = iface_data.get('identifier', iface_data.get('device', 'unknown'))
        iface_desc = iface_data.get('description', iface_data.get('device', 'N/A'))
        ipv4 = iface_data.get('ipv4', [])
        ipv6 = iface_data.get('ipv6', [])

        print(f"{iface_desc} ({iface_id})")

        if ipv4:
            for ip in ipv4:
                # IP address might be in format "192.168.1.1/24"
                addr = ip.get('ipaddr', '')
                if addr:
                    # Strip CIDR notation if present
                    clean_addr = addr.split('/')[0] if '/' in addr else addr
                    print(f"   IPv4: {clean_addr}")
                    ip_addresses.append({
                        'ip': clean_addr,
                        'interface': iface_desc,
                        'type': 'IPv4'
                    })

        if ipv6:
            for ip in ipv6:
                addr = ip.get('ipaddr', '')
                if addr:
                    # Strip CIDR notation if present
                    clean_addr = addr.split('/')[0] if '/' in addr else addr
                    print(f"   IPv6: {clean_addr}")
                    ip_addresses.append({
                        'ip': clean_addr,
                        'interface': iface_desc,
                        'type': 'IPv6'
                    })

        if not ipv4 and not ipv6:
            print("   (No IP addresses)")

        print()

    return ip_addresses


def select_instance(instances):
    """Select OpenVPN instance (auto or interactive)."""
    if len(instances) == 1:
        selected = instances[0]
        print(f"Auto-selected instance: {selected.get('description', 'N/A')}")
        return selected

    print("Available instances:")
    for i, inst in enumerate(instances, 1):
        print(f"  {i}. {inst.get('description', 'N/A')} ({inst.get('uuid', 'N/A')})")

    while True:
        try:
            choice = int(input(f"\nSelect instance (1-{len(instances)}): ")) - 1
            if 0 <= choice < len(instances):
                return instances[choice]
            print("Invalid selection. Try again.")
        except (ValueError, KeyboardInterrupt):
            print("\nOperation cancelled.")
            sys.exit(1)


def select_certificate(certs):
    """Select certificate (auto or interactive)."""
    if len(certs) == 1:
        selected = certs[0]
        print(f"Auto-selected certificate: {selected.get('descr', 'N/A')}")
        return selected

    print("\nAvailable certificates:")
    for i, cert in enumerate(certs, 1):
        print(f"  {i}. {cert.get('descr', 'N/A')} ({cert.get('uuid', 'N/A')})")

    while True:
        try:
            choice = int(input(f"\nSelect certificate (1-{len(certs)}): ")) - 1
            if 0 <= choice < len(certs):
                return certs[choice]
            print("Invalid selection. Try again.")
        except (ValueError, KeyboardInterrupt):
            print("\nOperation cancelled.")
            sys.exit(1)


def select_server_address(ip_addresses, prefer_interface='LAN'):
    """Select server address (auto or interactive)."""
    # Try to auto-select preferred interface (e.g., LAN for internal, WAN for external)
    preferred = [addr for addr in ip_addresses if prefer_interface.lower() in addr['interface'].lower()]

    if preferred and len(preferred) == 1:
        selected = preferred[0]['ip']
        print(f"Auto-selected {prefer_interface} address: {selected}")
        return selected

    print(f"\nAvailable server addresses:")
    print(f"Tip: Choose WAN for remote access, LAN for internal-only access\n")
    for i, addr in enumerate(ip_addresses, 1):
        print(f"  {i}. {addr['ip']:20s} ({addr['interface']} - {addr['type']})")

    while True:
        try:
            choice = int(input(f"\nSelect server address (1-{len(ip_addresses)}): ")) - 1
            if 0 <= choice < len(ip_addresses):
                return ip_addresses[choice]['ip']
            print("Invalid selection. Try again.")
        except (ValueError, KeyboardInterrupt):
            print("\nOperation cancelled.")
            sys.exit(1)


def generate_package(openvpn_api, trust_api, instance_uuid, cert_uuid, server_address):
    """Step 4: Generate client package."""
    print_section("STEP 4: Generate Client Package")

    print(f"Generating package with:")
    print(f"  Instance UUID: {instance_uuid}")
    print(f"  Certificate UUID: {cert_uuid}")
    print(f"  Server Address: {server_address}")
    print()

    try:
        packager = OVPNPackager(openvpn_api, trust_api)
        zip_path = packager.create_client_package(instance_uuid, cert_uuid, server_address)

        if zip_path and os.path.exists(zip_path):
            print(f"✅ Package generated successfully!")
            print(f"📦 Location: {zip_path}")
            print(f"📏 Size: {os.path.getsize(zip_path):,} bytes")
            return zip_path
        else:
            print(f"❌ Package generation failed!")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def verify_package(zip_path):
    """Step 5: Verify package contents."""
    print_section("STEP 5: Verify Package Contents")

    if not os.path.exists(zip_path):
        print(f"❌ Package not found: {zip_path}")
        return False

    expected_files = ['client.ovpn', 'ca.crt', 'client.crt', 'client.key', 'README.txt']

    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            file_list = zf.namelist()

            print(f"Package contains {len(file_list)} file(s):\n")

            for filename in file_list:
                info = zf.getinfo(filename)
                print(f"✅ {filename}")
                print(f"   Size: {info.file_size:,} bytes")
                print()

            # Check for expected files
            print("Verification:")
            all_present = True
            for expected in expected_files:
                if expected in file_list:
                    print(f"✅ {expected} - Present")
                else:
                    print(f"❌ {expected} - Missing")
                    all_present = False

            return all_present
    except Exception as e:
        print(f"❌ Error verifying package: {e}")
        return False


def main():
    """Run the complete client package generator."""
    print_section("OpenVPN Client Package Generator")

    # Get credentials from environment
    host = os.getenv('OPNSENSE_HOST')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([host, api_key, api_secret]):
        print("❌ Error: Missing environment variables!")
        print("\nRequired:")
        print("  export OPNSENSE_HOST='https://opnsense.example.com'")
        print("  export OPNSENSE_API_KEY='your-api-key'")
        print("  export OPNSENSE_API_SECRET='your-api-secret'")
        print("\nOptional:")
        print("  export OPNSENSE_VERIFY_SSL='false'")
        return 1

    print(f"Host: {host}")
    print(f"SSL Verification: {verify_ssl}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Initialize APIs
        openvpn_api = OpenVPNAPI(host, api_key, api_secret, verify_ssl)
        trust_api = TrustAPI(host, api_key, api_secret, verify_ssl)
        interfaces_api = InterfacesAPI(host, api_key, api_secret, verify_ssl)

        # Step 1: Discover instances
        instances = discover_instances(openvpn_api)
        if not instances:
            print("❌ No OpenVPN instances found!")
            return 1

        # Step 2: Discover certificates
        certs = discover_certificates(trust_api)
        if not certs:
            print("❌ No user certificates found!")
            return 1

        # Step 3: Discover IP addresses
        ip_addresses = discover_interfaces(interfaces_api)
        if not ip_addresses:
            print("❌ No IP addresses found!")
            return 1

        # Interactive/auto selection
        print_section("SELECT CONFIGURATION")

        selected_instance = select_instance(instances)
        selected_cert = select_certificate(certs)
        selected_address = select_server_address(ip_addresses, prefer_interface='LAN')

        # Step 4: Generate package
        zip_path = generate_package(
            openvpn_api,
            trust_api,
            selected_instance['uuid'],
            selected_cert['uuid'],
            selected_address
        )

        if not zip_path:
            return 1

        # Step 5: Verify package
        success = verify_package(zip_path)

        # Summary
        print_section("SUMMARY")
        if success:
            print("✅ All steps completed successfully!")
            print(f"\n📦 Package ready: {zip_path}")
            print("\nTo use:")
            print(f"  1. Extract: unzip {zip_path}")
            print(f"  2. Test connection: openvpn --config client.ovpn")
            print("\nOr transfer the .zip file to your client device and follow")
            print("the platform-specific instructions in README.txt")
        else:
            print("❌ Some verification steps failed!")
            return 1

        return 0

    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
