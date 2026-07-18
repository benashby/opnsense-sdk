#!/usr/bin/env python3
"""
End-to-end test for OpenVPN client package generator.

This automated test script validates the complete workflow:
1. Discover OpenVPN server instances
2. List available user certificates
3. List server IP addresses
4. Generate client package
5. Verify package contents

Unlike the interactive examples, this script auto-selects options for
automated testing and validation.

Usage:
    export OPNSENSE_HOST='https://opnsense.example.com'
    export OPNSENSE_API_KEY='your-api-key'
    export OPNSENSE_API_SECRET='your-api-secret'
    export OPNSENSE_VERIFY_SSL='false'

    python examples/test_client_package_generator.py
"""

import os
import sys
import zipfile
from datetime import datetime
from opnsense_client import OpenVPNAPI, TrustAPI, InterfacesAPI
from opnsense_client.ovpn_packager import OVPNPackager

def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_discover_instances(host, api_key, api_secret, verify_ssl):
    """Step 1: Discover OpenVPN server instances."""
    print_section("STEP 1: Discover OpenVPN Instances")

    api = OpenVPNAPI(host, api_key, api_secret, verify_ssl)
    result = api.instances.search()

    instances = result.get('rows', [])
    print(f"Found {len(instances)} OpenVPN instance(s):\n")

    for i, inst in enumerate(instances, 1):
        print(f"{i}. {inst.get('description', 'N/A')}")
        print(f"   UUID: {inst.get('uuid', 'N/A')}")
        print(f"   Role: {inst.get('role', 'N/A')}")
        print(f"   Protocol: {inst.get('proto', 'N/A')}")
        print(f"   Enabled: {inst.get('enabled', 'N/A')}")
        print()

    return instances

def test_discover_certificates(host, api_key, api_secret, verify_ssl):
    """Step 2: List user certificates."""
    print_section("STEP 2: Discover User Certificates")

    api = TrustAPI(host, api_key, api_secret, verify_ssl)
    result = api.cert.search()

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

def test_discover_interfaces(host, api_key, api_secret, verify_ssl):
    """Step 3: List server IP addresses."""
    print_section("STEP 3: Discover Server IP Addresses")

    api = InterfacesAPI(host, api_key, api_secret, verify_ssl)
    result = api.overview.interfaces_info(details=True)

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
                    ip_addresses.append(clean_addr)

        if ipv6:
            for ip in ipv6:
                addr = ip.get('ipaddr', '')
                if addr:
                    # Strip CIDR notation if present
                    clean_addr = addr.split('/')[0] if '/' in addr else addr
                    print(f"   IPv6: {clean_addr}")
                    ip_addresses.append(clean_addr)

        if not ipv4 and not ipv6:
            print("   (No IP addresses)")

        print()

    return ip_addresses

def test_generate_package(host, api_key, api_secret, verify_ssl, instance_uuid: str, cert_uuid: str, server_address: str):
    """Step 4: Generate client package."""
    print_section("STEP 4: Generate Client Package")

    print(f"Generating package with:")
    print(f"  Instance UUID: {instance_uuid}")
    print(f"  Certificate UUID: {cert_uuid}")
    print(f"  Server Address: {server_address}")
    print()

    openvpn_api = OpenVPNAPI(host, api_key, api_secret, verify_ssl)
    trust_api = TrustAPI(host, api_key, api_secret, verify_ssl)

    packager = OVPNPackager(openvpn_api, trust_api)
    zip_path = packager.create_client_package(instance_uuid, cert_uuid, server_address)

    if zip_path and os.path.exists(zip_path):
        print(f"✅ Package generated successfully!")
        print(f"📦 Location: {zip_path}")
        print(f"📏 Size: {os.path.getsize(zip_path):,} bytes")
    else:
        print(f"❌ Package generation failed!")

    return zip_path

def test_verify_package(zip_path: str):
    """Step 5: Verify package contents."""
    print_section("STEP 5: Verify Package Contents")

    if not os.path.exists(zip_path):
        print(f"❌ Package not found: {zip_path}")
        return False

    expected_files = ['client.ovpn', 'ca.crt', 'client.crt', 'client.key', 'README.txt']

    with zipfile.ZipFile(zip_path, 'r') as zf:
        file_list = zf.namelist()

        print(f"Package contains {len(file_list)} file(s):\n")

        for filename in file_list:
            info = zf.getinfo(filename)
            print(f"✅ {filename}")
            print(f"   Size: {info.file_size:,} bytes")
            print(f"   Compressed: {info.compress_size:,} bytes")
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

        # Quick content check
        print("\nContent preview:")

        # Check .ovpn file
        if 'client.ovpn' in file_list:
            ovpn_content = zf.read('client.ovpn').decode('utf-8')
            print(f"\nclient.ovpn ({len(ovpn_content)} chars):")
            print("---")
            print(ovpn_content[:500])
            if len(ovpn_content) > 500:
                print("... (truncated)")
            print("---")

        # Check README
        if 'README.txt' in file_list:
            readme_content = zf.read('README.txt').decode('utf-8')
            print(f"\nREADME.txt ({len(readme_content)} chars):")
            print("---")
            print(readme_content[:300])
            if len(readme_content) > 300:
                print("... (truncated)")
            print("---")

        return all_present

def main():
    """Run the complete end-to-end test."""
    print_section("OpenVPN Client Package Generator - End-to-End Test")

    # Get credentials from environment
    OPNSENSE_HOST = os.getenv('OPNSENSE_HOST')
    OPNSENSE_API_KEY = os.getenv('OPNSENSE_API_KEY')
    OPNSENSE_API_SECRET = os.getenv('OPNSENSE_API_SECRET')
    OPNSENSE_VERIFY_SSL = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET]):
        print("❌ Error: Missing environment variables!")
        print("\nRequired:")
        print("  export OPNSENSE_HOST='https://opnsense.example.com'")
        print("  export OPNSENSE_API_KEY='your-api-key'")
        print("  export OPNSENSE_API_SECRET='your-api-secret'")
        print("\nOptional:")
        print("  export OPNSENSE_VERIFY_SSL='false'")
        return 1

    print(f"Host: {OPNSENSE_HOST}")
    print(f"SSL Verification: {OPNSENSE_VERIFY_SSL}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Step 1: Discover instances
        instances = test_discover_instances(OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET, OPNSENSE_VERIFY_SSL)
        if not instances:
            print("❌ No OpenVPN instances found!")
            return 1

        # Step 2: Discover certificates
        certs = test_discover_certificates(OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET, OPNSENSE_VERIFY_SSL)
        if not certs:
            print("❌ No user certificates found!")
            return 1

        # Step 3: Discover IP addresses
        ip_addresses = test_discover_interfaces(OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET, OPNSENSE_VERIFY_SSL)
        if not ip_addresses:
            print("❌ No IP addresses found!")
            return 1

        # Interactive or auto selection
        print_section("SELECT TEST PARAMETERS")

        # Select instance (auto-select if only one)
        if len(instances) == 1:
            selected_instance = instances[0]
            print(f"Auto-selected instance: {selected_instance.get('description', 'N/A')}")
        else:
            print("Available instances:")
            for i, inst in enumerate(instances, 1):
                print(f"  {i}. {inst.get('description', 'N/A')} ({inst.get('uuid', 'N/A')})")
            instance_choice = int(input(f"\nSelect instance (1-{len(instances)}): ")) - 1
            selected_instance = instances[instance_choice]

        # Select certificate (auto-select if only one)
        if len(certs) == 1:
            selected_cert = certs[0]
            print(f"Auto-selected certificate: {selected_cert.get('descr', 'N/A')}")
        else:
            print("\nAvailable certificates:")
            for i, cert in enumerate(certs, 1):
                print(f"  {i}. {cert.get('descr', 'N/A')} ({cert.get('uuid', 'N/A')})")
            cert_choice = int(input(f"\nSelect certificate (1-{len(certs)}): ")) - 1
            selected_cert = certs[cert_choice]

        # Select server address (default to LAN IP if available)
        lan_ips = [addr for addr in ip_addresses if addr.startswith('192.168.1.')]
        if lan_ips:
            selected_address = lan_ips[0]
            print(f"Auto-selected LAN address: {selected_address}")
        else:
            print("\nAvailable server addresses:")
            for i, addr in enumerate(ip_addresses, 1):
                print(f"  {i}. {addr}")
            addr_choice = int(input(f"\nSelect server address (1-{len(ip_addresses)}): ")) - 1
            selected_address = ip_addresses[addr_choice]

        # Step 4: Generate package
        zip_path = test_generate_package(
            OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET, OPNSENSE_VERIFY_SSL,
            selected_instance['uuid'],
            selected_cert['uuid'],
            selected_address
        )

        if not zip_path:
            return 1

        # Step 5: Verify package
        success = test_verify_package(zip_path)

        # Summary
        print_section("TEST SUMMARY")
        if success:
            print("✅ All tests passed!")
            print(f"\n📦 Package ready: {zip_path}")
            print("\nYou can now:")
            print(f"  1. Extract: unzip {zip_path}")
            print(f"  2. Test connection: openvpn --config client.ovpn")
        else:
            print("❌ Some tests failed!")
            return 1

        return 0

    except KeyboardInterrupt:
        print("\n\n❌ Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
