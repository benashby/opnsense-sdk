#!/usr/bin/env python3
"""
Quickstart Example - OPNsense SDK

This is the simplest example to get started with the OPNsense SDK.
It shows how to connect and list basic information.

Setup:
    export OPNSENSE_HOST='https://opnsense.example.com'
    export OPNSENSE_API_KEY='your-api-key'
    export OPNSENSE_API_SECRET='your-api-secret'
    export OPNSENSE_VERIFY_SSL='false'  # Optional, defaults to true

Usage:
    python examples/01_quickstart.py
"""

import os
import sys
from pathlib import Path

# Add parent directory to path for local imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from opnsense_client import OpenVPNAPI, FirewallAPI


def main():
    # Get credentials from environment
    host = os.getenv('OPNSENSE_HOST')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'

    if not all([host, api_key, api_secret]):
        print("Error: Please set OPNSENSE_HOST, OPNSENSE_API_KEY, and OPNSENSE_API_SECRET")
        return 1

    print("=" * 70)
    print("OPNsense SDK - Quickstart")
    print("=" * 70)
    print(f"\nConnecting to: {host}")

    # Example 1: List OpenVPN instances
    print("\n1. OpenVPN Instances:")
    print("-" * 70)
    openvpn = OpenVPNAPI(host, api_key, api_secret, verify_ssl)
    instances = openvpn.instances.search()

    for inst in instances.get('rows', []):
        print(f"  • {inst.get('description', 'N/A')}")
        print(f"    Role: {inst.get('role', 'N/A')}")
        print(f"    Enabled: {inst.get('enabled', 'N/A')}")
        print()

    # Example 2: List active OpenVPN sessions
    print("2. Active OpenVPN Sessions:")
    print("-" * 70)
    sessions = openvpn.service.search_sessions()

    session_rows = sessions.get('rows', [])
    if session_rows:
        for session in session_rows:
            print(f"  • {session.get('common_name', 'N/A')}")
            print(f"    IP: {session.get('virtual_address', 'N/A')}")
            print(f"    Connected: {session.get('connected_since', 'N/A')}")
            print()
    else:
        print("  No active sessions")

    # Example 3: List firewall rules
    print("\n3. Firewall Rules (first 5):")
    print("-" * 70)
    firewall = FirewallAPI(host, api_key, api_secret, verify_ssl)
    rules = firewall.filter.search_rule({'rowCount': 5})

    for rule in rules.get('rows', []):
        print(f"  • {rule.get('description', 'N/A')}")
        print(f"    Interface: {rule.get('interface', 'N/A')}")
        print(f"    Enabled: {rule.get('enabled', 'N/A')}")
        print()

    print("=" * 70)
    print("Done! Check other examples for more advanced usage.")
    print("=" * 70)

    return 0


if __name__ == '__main__':
    sys.exit(main())
