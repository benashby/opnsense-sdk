#!/usr/bin/env python3
"""
OpenVPN Service Management

This example shows how to manage the OpenVPN service:
- List active sessions
- View routes
- Start/stop/restart service
- Monitor service status

Setup:
    export OPNSENSE_HOST='https://opnsense.example.com'
    export OPNSENSE_API_KEY='your-api-key'
    export OPNSENSE_API_SECRET='your-api-secret'
    export OPNSENSE_VERIFY_SSL='false'

Usage:
    python examples/04_openvpn_service.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from opnsense_client import OpenVPNAPI


def list_sessions(api):
    """List active OpenVPN sessions"""
    print("\nActive OpenVPN Sessions:")
    print("-" * 70)

    sessions = api.service.search_sessions()
    session_rows = sessions.get('rows', [])

    if not session_rows:
        print("  No active sessions")
        return

    for session in session_rows:
        print(f"  • User: {session.get('common_name', 'N/A')}")
        print(f"    Virtual IP: {session.get('virtual_address', 'N/A')}")
        print(f"    Real IP: {session.get('real_address', 'N/A')}")
        print(f"    Connected since: {session.get('connected_since', 'N/A')}")
        print(f"    Bytes sent: {session.get('bytes_sent', 'N/A')}")
        print(f"    Bytes received: {session.get('bytes_received', 'N/A')}")
        print()


def list_routes(api):
    """List OpenVPN routes"""
    print("\nOpenVPN Routes:")
    print("-" * 70)

    routes = api.service.search_routes()
    route_rows = routes.get('rows', [])

    if not route_rows:
        print("  No routes configured")
        return

    for route in route_rows:
        print(f"  • Network: {route.get('network', 'N/A')}")
        print(f"    Via: {route.get('via', 'N/A')}")
        print(f"    Common Name: {route.get('common_name', 'N/A')}")
        print()


def list_instances(api):
    """List OpenVPN instances with their status"""
    print("\nOpenVPN Instances:")
    print("-" * 70)

    instances = api.instances.search()
    instance_rows = instances.get('rows', [])

    for inst in instance_rows:
        print(f"  • {inst.get('description', 'N/A')}")
        print(f"    UUID: {inst.get('uuid')}")
        print(f"    Role: {inst.get('role', 'N/A')}")
        print(f"    Protocol: {inst.get('proto', 'N/A')}")
        print(f"    Port: {inst.get('local_port', 'N/A')}")
        print(f"    Enabled: {'Yes' if inst.get('enabled') == '1' else 'No'}")
        print()

    return instance_rows


def service_operations(api):
    """Demonstrate service control operations"""
    print("\nService Operations:")
    print("-" * 70)
    print("\nNOTE: These operations affect your running OpenVPN service!")
    print("They are commented out for safety. Uncomment to use.\n")

    print("Available operations:")
    print("  • api.service.restart_service()  - Restart OpenVPN service")
    print("  • api.service.stop_service()     - Stop OpenVPN service")
    print("  • api.service.start_service()    - Start OpenVPN service")
    print("  • api.service.reconfigure()      - Reconfigure service")

    # Uncomment to actually perform operations:
    # print("\nRestarting OpenVPN service...")
    # result = api.service.restart_service()
    # print(f"Result: {result}")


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
    print("OpenVPN Service Management")
    print("=" * 70)

    # Initialize API
    api = OpenVPNAPI(host, api_key, api_secret, verify_ssl)

    # List instances
    instances = list_instances(api)

    # List active sessions
    list_sessions(api)

    # List routes
    list_routes(api)

    # Show service operations (commented for safety)
    service_operations(api)

    print("\n" + "=" * 70)
    print("Done!")
    print("=" * 70)

    return 0


if __name__ == '__main__':
    sys.exit(main())
