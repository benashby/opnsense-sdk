#!/usr/bin/env python3
"""
OpenVPN Client Package Generator

This example shows how to generate a complete OpenVPN client package
with certificates and configuration files.

The generated package includes:
- client.ovpn (configuration file)
- ca.crt (CA certificate)
- client.crt (client certificate)
- client.key (client private key)
- ta.key (TLS auth key, if configured)
- README.txt (connection instructions)

Setup:
    export OPNSENSE_HOST='https://opnsense.example.com'
    export OPNSENSE_API_KEY='your-api-key'
    export OPNSENSE_API_SECRET='your-api-secret'
    export OPNSENSE_VERIFY_SSL='false'

Usage:
    python examples/02_openvpn_client_package.py

The package will be saved to /tmp/opnsense-vpn-{username}-{timestamp}.zip
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from opnsense_client import OpenVPNAPI, TrustAPI, InterfacesAPI
from opnsense_client.ovpn_packager import OVPNPackager


def discover_instances(openvpn_api):
    """List available OpenVPN instances"""
    result = openvpn_api.instances.search()
    instances = result.get('rows', [])

    print(f"Found {len(instances)} OpenVPN instance(s):")
    for i, inst in enumerate(instances, 1):
        print(f"{i}. {inst.get('description', 'N/A')} (UUID: {inst.get('uuid')})")
        print(f"   Role: {inst.get('role')}, Protocol: {inst.get('proto')}")

    return instances


def discover_certificates(trust_api):
    """List available user certificates"""
    result = trust_api.cert.search()
    all_certs = result.get('rows', [])
    user_certs = [cert for cert in all_certs if cert.get('is_user') == '1']

    print(f"\nFound {len(user_certs)} user certificate(s):")
    for i, cert in enumerate(user_certs, 1):
        print(f"{i}. {cert.get('descr', 'N/A')} (UUID: {cert.get('uuid')})")

    return user_certs


def discover_server_ips(interfaces_api):
    """List available server IP addresses"""
    result = interfaces_api.overview.interfaces_info(details=True)
    ip_list = []

    print("\nAvailable server IP addresses:")
    for iface in result.get('rows', []):
        desc = iface.get('description', iface.get('device', 'N/A'))

        for ip_entry in iface.get('ipv4', []):
            ip = ip_entry.get('ipaddr', '').split('/')[0]
            if ip and desc in ['WAN', 'LAN']:  # Focus on WAN/LAN
                ip_list.append({'ip': ip, 'interface': desc})
                print(f"{len(ip_list)}. {ip:20s} ({desc})")

    return ip_list


def main():
    # Get credentials
    host = os.getenv('OPNSENSE_HOST')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([host, api_key, api_secret]):
        print("Error: Please set OPNSENSE_HOST, OPNSENSE_API_KEY, and OPNSENSE_API_SECRET")
        return 1

    print("=" * 70)
    print("OpenVPN Client Package Generator")
    print("=" * 70)

    # Initialize APIs
    openvpn_api = OpenVPNAPI(host, api_key, api_secret, verify_ssl)
    trust_api = TrustAPI(host, api_key, api_secret, verify_ssl)
    interfaces_api = InterfacesAPI(host, api_key, api_secret, verify_ssl)

    # Step 1: Discover resources
    instances = discover_instances(openvpn_api)
    if not instances:
        print("\nError: No OpenVPN instances found!")
        return 1

    certificates = discover_certificates(trust_api)
    if not certificates:
        print("\nError: No user certificates found!")
        return 1

    server_ips = discover_server_ips(interfaces_api)
    if not server_ips:
        print("\nError: No server IP addresses found!")
        return 1

    # Step 2: Select instance (auto-select if only one)
    print("\n" + "=" * 70)
    if len(instances) == 1:
        selected_instance = instances[0]
        print(f"Auto-selected instance: {selected_instance.get('description')}")
    else:
        choice = int(input(f"Select instance (1-{len(instances)}): ")) - 1
        selected_instance = instances[choice]

    # Step 3: Select certificate (auto-select if only one)
    if len(certificates) == 1:
        selected_cert = certificates[0]
        print(f"Auto-selected certificate: {selected_cert.get('descr')}")
    else:
        choice = int(input(f"Select certificate (1-{len(certificates)}): ")) - 1
        selected_cert = certificates[choice]

    # Step 4: Select server IP
    print("\nTip: Use WAN IP for remote access, LAN for internal only")
    choice = int(input(f"Select server IP (1-{len(server_ips)}): ")) - 1
    server_address = server_ips[choice]['ip']

    # Step 5: Generate package
    print("\n" + "=" * 70)
    print("Generating OpenVPN client package...")
    print(f"  Instance: {selected_instance.get('description')}")
    print(f"  Certificate: {selected_cert.get('descr')}")
    print(f"  Server: {server_address}")

    try:
        packager = OVPNPackager(openvpn_api, trust_api)
        zip_path = packager.create_client_package(
            instance_uuid=selected_instance['uuid'],
            cert_uuid=selected_cert['uuid'],
            server_address=server_address
        )

        print("\n✓ SUCCESS!")
        print(f"\n📦 Package: {zip_path}")
        print("\nTo use:")
        print(f"  1. Transfer: scp {zip_path} user@remote:/tmp/")
        print(f"  2. Extract: unzip {os.path.basename(zip_path)}")
        print(f"  3. Connect: openvpn --config client.ovpn")

        return 0

    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
