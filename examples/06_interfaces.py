#!/usr/bin/env python3
"""
Interface Management Demo - Complete interface configuration

This script demonstrates how to:
1. View all interface types
2. Manage VLAN interfaces
3. Manage bridge interfaces
4. Manage virtual IPs (CARP)
5. View tunnel interfaces (GIF, GRE, VXLAN)
6. Manage static ARP/NDP entries
"""

import os
import sys
from dotenv import load_dotenv
from opnsense_client import InterfacesAPI

def main():
    # Load environment variables
    load_dotenv()

    host = os.getenv('OPNSENSE_HOST')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([host, api_key, api_secret]):
        print("Error: Missing required environment variables")
        print("Please set: OPNSENSE_HOST, OPNSENSE_API_KEY, OPNSENSE_API_SECRET")
        sys.exit(1)

    # Initialize API
    interfaces = InterfacesAPI(host, api_key, api_secret, verify_ssl)

    print("=== OPNsense Interface Management Demo ===\n")

    # 1. Basic interface overview
    print("1. Interface Overview:")
    print("-" * 60)
    overview = interfaces.overview.interfaces_info(details=True)
    if overview.get('rows'):
        for iface in overview['rows']:
            identifier = iface.get('identifier', 'N/A')
            description = iface.get('descr', 'N/A')
            ipaddr = iface.get('ipaddr', 'N/A')
            status = iface.get('status', 'N/A')
            print(f"  {identifier} ({description}): {ipaddr} - {status}")
    print()

    # 2. List VLAN interfaces
    print("2. VLAN Interfaces:")
    print("-" * 60)
    vlans = interfaces.vlan.search_item()
    if vlans.get('rows'):
        for vlan in vlans['rows']:
            tag = vlan.get('tag', 'N/A')
            parent = vlan.get('parent', 'N/A')
            description = vlan.get('descr', 'No description')
            print(f"  VLAN {tag} on {parent}: {description}")
    else:
        print("  No VLANs configured")
    print()

    # 3. List bridge interfaces
    print("3. Bridge Interfaces:")
    print("-" * 60)
    bridges = interfaces.bridge.search_item()
    if bridges.get('rows'):
        for bridge in bridges['rows']:
            members = bridge.get('members', 'N/A')
            description = bridge.get('descr', 'No description')
            print(f"  Bridge: {description}")
            print(f"    Members: {members}")
    else:
        print("  No bridges configured")
    print()

    # 4. List virtual IPs (CARP, Alias, etc.)
    print("4. Virtual IPs:")
    print("-" * 60)
    vips = interfaces.vip.search_item()
    if vips.get('rows'):
        for vip in vips['rows']:
            mode = vip.get('mode', 'N/A')
            interface = vip.get('interface', 'N/A')
            subnet = vip.get('subnet', 'N/A')
            description = vip.get('descr', 'No description')
            print(f"  {mode} on {interface}: {subnet}")
            print(f"    Description: {description}")
    else:
        print("  No virtual IPs configured")

    # Show available VHID for CARP
    unused_vhid = interfaces.vip.get_unused_vhid()
    if unused_vhid.get('vhid'):
        print(f"  Next available CARP VHID: {unused_vhid.get('vhid')}")
    print()

    # 5. List GIF tunnels
    print("5. GIF Tunnel Interfaces:")
    print("-" * 60)
    gifs = interfaces.gif.search_item()
    if gifs.get('rows'):
        for gif in gifs['rows']:
            local = gif.get('local', 'N/A')
            remote = gif.get('remote', 'N/A')
            description = gif.get('descr', 'No description')
            print(f"  GIF: {local} <-> {remote}")
            print(f"    Description: {description}")
    else:
        print("  No GIF tunnels configured")
    print()

    # 6. List GRE tunnels
    print("6. GRE Tunnel Interfaces:")
    print("-" * 60)
    gres = interfaces.gre.search_item()
    if gres.get('rows'):
        for gre in gres['rows']:
            local = gre.get('local', 'N/A')
            remote = gre.get('remote', 'N/A')
            description = gre.get('descr', 'No description')
            print(f"  GRE: {local} <-> {remote}")
            print(f"    Description: {description}")
    else:
        print("  No GRE tunnels configured")
    print()

    # 7. List VXLAN interfaces
    print("7. VXLAN Tunnel Interfaces:")
    print("-" * 60)
    vxlans = interfaces.vxlan.search_item()
    if vxlans.get('rows'):
        for vxlan in vxlans['rows']:
            vni = vxlan.get('vxlanid', 'N/A')
            local = vxlan.get('local', 'N/A')
            remote = vxlan.get('remote', 'N/A')
            description = vxlan.get('descr', 'No description')
            print(f"  VXLAN VNI {vni}: {local} <-> {remote}")
            print(f"    Description: {description}")
    else:
        print("  No VXLAN tunnels configured")
    print()

    # 8. List LAGG (Link Aggregation) interfaces
    print("8. LAGG (Link Aggregation) Interfaces:")
    print("-" * 60)
    laggs = interfaces.lagg.search_item()
    if laggs.get('rows'):
        for lagg in laggs['rows']:
            members = lagg.get('members', 'N/A')
            proto = lagg.get('proto', 'N/A')
            description = lagg.get('descr', 'No description')
            print(f"  LAGG ({proto}): {description}")
            print(f"    Members: {members}")
    else:
        print("  No LAGG interfaces configured")
    print()

    # 9. List static ARP/NDP entries
    print("9. Static ARP/NDP Entries:")
    print("-" * 60)
    neighbors = interfaces.neighbor.search_item()
    if neighbors.get('rows'):
        for neighbor in neighbors['rows']:
            ip = neighbor.get('ip', 'N/A')
            mac = neighbor.get('mac', 'N/A')
            interface = neighbor.get('interface', 'N/A')
            print(f"  {ip} -> {mac} (on {interface})")
    else:
        print("  No static neighbor entries configured")
    print()

    # 10. List loopback interfaces
    print("10. Loopback Interfaces:")
    print("-" * 60)
    loopbacks = interfaces.loopback.search_item()
    if loopbacks.get('rows'):
        for loopback in loopbacks['rows']:
            description = loopback.get('descr', 'No description')
            print(f"  Loopback: {description}")
    else:
        print("  No loopback interfaces configured")
    print()

    print("=== Demo Complete ===")

if __name__ == "__main__":
    main()
