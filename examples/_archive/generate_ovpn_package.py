#!/usr/bin/env python3
"""
Example: Generate OpenVPN Client Package

This script demonstrates how to generate a complete OpenVPN client package
with separate certificate files, configuration, and README.

The package is saved as a zip file in /tmp/ with all necessary files for
connecting to the OpenVPN server.
"""

import os
from opnsense_client import OpenVPNAPI, TrustAPI, InterfacesAPI
from opnsense_client.ovpn_packager import OVPNPackager


def main():
    # Get credentials from environment
    host = os.getenv('OPNSENSE_HOST')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([host, api_key, api_secret]):
        print("Error: Please set OPNSENSE_HOST, OPNSENSE_API_KEY, and OPNSENSE_API_SECRET")
        return

    # Initialize APIs
    print("Connecting to OPNsense...")
    openvpn = OpenVPNAPI(host, api_key, api_secret, verify_ssl)
    trust = TrustAPI(host, api_key, api_secret, verify_ssl)
    interfaces = InterfacesAPI(host, api_key, api_secret, verify_ssl)

    # List OpenVPN instances
    print("\nAvailable OpenVPN Instances:")
    print("-" * 60)
    instances = openvpn.instances.search()
    if 'rows' in instances:
        for idx, instance in enumerate(instances['rows'], 1):
            print(f"{idx}. {instance.get('description', 'N/A')}")
            print(f"   UUID: {instance.get('uuid')}")
            print(f"   Role: {instance.get('role', 'N/A')}")
            print(f"   Port: {instance.get('local_port', 'N/A')}")
            print()

        # Get instance selection
        while True:
            try:
                choice = int(input("Select instance number: "))
                if 1 <= choice <= len(instances['rows']):
                    selected_instance = instances['rows'][choice - 1]
                    instance_uuid = selected_instance['uuid']
                    break
                print("Invalid selection. Try again.")
            except (ValueError, KeyboardInterrupt):
                print("\nOperation cancelled.")
                return
    else:
        print("No instances found.")
        return

    # List available IP addresses
    print("\nAvailable Server IP Addresses:")
    print("-" * 60)
    interface_list = interfaces.overview.interfaces_info(details=True)
    available_ips = []

    if 'rows' in interface_list:
        for iface in interface_list['rows']:
            name = iface.get('identifier', iface.get('device', 'N/A'))
            desc = iface.get('description', iface.get('device', ''))
            ipv4_list = iface.get('ipv4', [])

            for ip_entry in ipv4_list:
                ipv4 = ip_entry.get('ipaddr', '')
                if ipv4:
                    # Extract IP without CIDR
                    ip = ipv4.split('/')[0]
                    available_ips.append({
                        'ip': ip,
                        'name': name,
                        'desc': desc
                    })
                    print(f"{len(available_ips)}. {ip:15s} ({name} - {desc})")

    if not available_ips:
        print("No IP addresses found.")
        return

    # Get IP selection
    print("\nNote: Choose a public IP for remote access, or local IP for LAN-only access.")
    while True:
        try:
            choice = int(input("Select IP address number: "))
            if 1 <= choice <= len(available_ips):
                server_address = available_ips[choice - 1]['ip']
                break
            print("Invalid selection. Try again.")
        except (ValueError, KeyboardInterrupt):
            print("\nOperation cancelled.")
            return

    # List available certificates
    print("\nAvailable Client Certificates:")
    print("-" * 60)
    cert_result = trust.cert.search()
    available_certs = []

    if 'rows' in cert_result:
        # Filter for user certificates only
        user_certs = [cert for cert in cert_result['rows'] if cert.get('is_user') == '1']

        for cert in user_certs:
            cert_uuid = cert.get('uuid')
            cert_desc = cert.get('descr', 'N/A')
            username = cert_desc  # Use description as username
            available_certs.append({
                'uuid': cert_uuid,
                'user': username,
                'desc': cert_desc
            })
            print(f"{len(available_certs)}. Certificate: {cert_desc}")
            print(f"   UUID: {cert_uuid}")
            print()

    if not available_certs:
        print("No certificates found.")
        return

    # Get certificate selection
    while True:
        try:
            choice = int(input("Select certificate number: "))
            if 1 <= choice <= len(available_certs):
                selected_cert = available_certs[choice - 1]
                cert_uuid = selected_cert['uuid']
                default_name = selected_cert['user']
                break
            print("Invalid selection. Try again.")
        except (ValueError, KeyboardInterrupt):
            print("\nOperation cancelled.")
            return

    # Get client name
    client_name = input(f"Enter client name (default: {default_name}): ").strip()
    if not client_name:
        client_name = default_name

    # Generate the package
    print(f"\nGenerating OpenVPN client package...")
    print(f"  Instance: {selected_instance.get('description')}")
    print(f"  Server: {server_address}")
    print(f"  Certificate: {selected_cert['desc']}")
    print(f"  Client Name: {client_name}")
    print()

    try:
        packager = OVPNPackager(openvpn, trust)
        zip_path = packager.create_client_package(
            instance_uuid=instance_uuid,
            cert_uuid=cert_uuid,
            server_address=server_address,
            client_name=client_name
        )

        print(f"✓ Success! Client package generated:")
        print(f"  {zip_path}")
        print()
        print("Package contents:")
        print("  - client.ovpn       OpenVPN configuration file")
        print("  - ca.crt            Certificate Authority certificate")
        print("  - client.crt        Client certificate")
        print("  - client.key        Client private key")
        print("  - ta.key            TLS authentication key (if configured)")
        print("  - README.txt        Connection instructions")
        print()
        print("To use:")
        print(f"  1. Extract the zip file")
        print(f"  2. Follow instructions in README.txt")
        print(f"  3. Or run: openvpn --config client.ovpn")

    except Exception as e:
        print(f"✗ Error generating package: {e}")


if __name__ == "__main__":
    main()
