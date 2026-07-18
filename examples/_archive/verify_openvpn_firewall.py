#!/usr/bin/env python3
"""
OpenVPN Firewall Verification Script

This script demonstrates how to use the Firewall, Diagnostics, and Interfaces APIs
to verify that your OpenVPN server is properly configured in the firewall.

It checks:
1. Firewall rules for port 1194 (or custom port)
2. WAN public IP address
3. Firewall logs for blocked traffic on OpenVPN port
4. Active firewall states for OpenVPN connections
5. Routing table for OpenVPN routes
"""

import os
import sys
from opnsense_client import FirewallAPI, DiagnosticsAPI, InterfacesAPI


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)


def check_firewall_rules(firewall_api, port=1194):
    """Check for firewall rules related to OpenVPN port"""
    print_section(f"Firewall Rules (port {port})")

    try:
        # Search for rules containing the port number
        result = firewall_api.filter.search_rule({'searchPhrase': str(port)})

        if 'rows' in result and result['rows']:
            print(f"✓ Found {len(result['rows'])} rule(s) related to port {port}:")
            for rule in result['rows']:
                enabled = "✓ enabled" if rule.get('enabled') == '1' else "✗ disabled"
                description = rule.get('description', 'No description')
                interface = rule.get('interface', 'Unknown')
                action = rule.get('action', 'Unknown')
                print(f"  [{enabled}] {description} ({interface} -> {action})")
        else:
            print(f"⚠ No firewall rules found for port {port}")
            print("  You may need to create a WAN rule to allow UDP 1194")

        return result
    except Exception as e:
        print(f"✗ Error checking firewall rules: {e}")
        return None


def get_wan_ip(interfaces_api):
    """Get WAN public IP address"""
    print_section("WAN Public IP Address")

    try:
        interfaces = interfaces_api.overview.interfaces_info()

        # Find WAN interface
        wan_interface = None
        if isinstance(interfaces, dict) and 'interfaces' in interfaces:
            for iface in interfaces['interfaces']:
                if iface.get('identifier', '').lower() == 'wan':
                    wan_interface = iface
                    break
        elif isinstance(interfaces, list):
            for iface in interfaces:
                if iface.get('identifier', '').lower() == 'wan':
                    wan_interface = iface
                    break

        if wan_interface:
            ip = wan_interface.get('ipaddr', 'Unknown')
            status = wan_interface.get('status', 'Unknown')
            print(f"✓ WAN Interface: {ip} (status: {status})")
            return ip
        else:
            print("⚠ Could not find WAN interface")
            return None
    except Exception as e:
        print(f"✗ Error getting WAN IP: {e}")
        return None


def check_firewall_logs(diag_api, port=1194):
    """Check firewall logs for blocked traffic on OpenVPN port"""
    print_section(f"Firewall Logs (blocked traffic on port {port})")

    try:
        # Get recent blocked traffic
        logs = diag_api.firewall.log({'limit': 100})

        blocked_count = 0
        if 'rows' in logs:
            for entry in logs['rows']:
                # Check if log entry relates to our port
                dst_port = entry.get('dst_port', '')
                action = entry.get('action', '')
                if str(port) in str(dst_port) and 'block' in action.lower():
                    blocked_count += 1
                    timestamp = entry.get('timestamp', 'Unknown time')
                    src = entry.get('src', 'Unknown')
                    print(f"  {timestamp}: Blocked from {src}")

        if blocked_count == 0:
            print(f"✓ No recent blocks on port {port} (good!)")
        else:
            print(f"⚠ Found {blocked_count} blocked connection(s)")
            print("  Consider reviewing your firewall rules")

        return logs
    except Exception as e:
        print(f"✗ Error checking firewall logs: {e}")
        return None


def check_active_connections(diag_api, port=1194):
    """Check active firewall states for OpenVPN connections"""
    print_section(f"Active OpenVPN Connections (port {port})")

    try:
        states = diag_api.firewall.query_states()

        openvpn_connections = 0
        if 'rows' in states:
            for state in states['rows']:
                # Look for connections on OpenVPN port
                dst_port = state.get('dst_port', '')
                if str(port) in str(dst_port):
                    openvpn_connections += 1
                    src = state.get('src', 'Unknown')
                    dst = state.get('dst', 'Unknown')
                    print(f"  Connection: {src} -> {dst}")

        if openvpn_connections > 0:
            print(f"\n✓ Found {openvpn_connections} active OpenVPN connection(s)")
        else:
            print(f"⚠ No active connections on port {port}")
            print("  This is normal if no clients are currently connected")

        return states
    except Exception as e:
        print(f"✗ Error checking active connections: {e}")
        return None


def check_routing_table(diag_api):
    """Check routing table for OpenVPN routes"""
    print_section("Routing Table")

    try:
        routes = diag_api.interface.get_routes()

        openvpn_routes = []
        default_gateway = None

        if 'rows' in routes:
            for route in routes['rows']:
                destination = route.get('destination', '')
                gateway = route.get('gateway', '')
                interface = route.get('interface', '')

                # Look for default route
                if destination == 'default' or destination == '0.0.0.0/0':
                    default_gateway = gateway
                    print(f"  Default gateway: {gateway}")

                # Look for OpenVPN tunnel routes (typically 10.x.x.x)
                if 'tun' in interface.lower() or 'ovpn' in interface.lower():
                    openvpn_routes.append(route)
                    print(f"  OpenVPN route: {destination} via {gateway} ({interface})")

        if openvpn_routes:
            print(f"\n✓ Found {len(openvpn_routes)} OpenVPN route(s)")
        else:
            print("\n⚠ No OpenVPN routes found")
            print("  This is normal if OpenVPN server is not running")

        return routes
    except Exception as e:
        print(f"✗ Error checking routing table: {e}")
        return None


def print_summary(results):
    """Print summary of verification results"""
    print_section("Summary")

    has_rules = results.get('rules') is not None
    has_wan_ip = results.get('wan_ip') is not None
    logs_ok = results.get('logs') is not None
    has_states = results.get('states') is not None
    has_routes = results.get('routes') is not None

    all_good = all([has_rules, has_wan_ip, logs_ok, has_states, has_routes])

    if all_good:
        print("✓ All checks completed successfully!")
        print("\nYour OpenVPN firewall configuration appears to be working.")
        print(f"\nClients should connect to: {results['wan_ip']}:1194 (UDP)")
    else:
        print("⚠ Some checks failed or returned warnings.")
        print("\nReview the output above for details.")


def main():
    """Main verification script"""
    # Get credentials from environment or use defaults
    host = os.getenv('OPNSENSE_HOST', 'https://192.168.1.1')
    api_key = os.getenv('OPNSENSE_API_KEY')
    api_secret = os.getenv('OPNSENSE_API_SECRET')
    verify_ssl = os.getenv('OPNSENSE_VERIFY_SSL', 'true').lower() == 'true'
    openvpn_port = int(os.getenv('OPENVPN_PORT', '1194'))

    if not api_key or not api_secret:
        print("Error: OPNSENSE_API_KEY and OPNSENSE_API_SECRET environment variables required")
        print("\nUsage:")
        print("  export OPNSENSE_HOST='https://your-opnsense.local'")
        print("  export OPNSENSE_API_KEY='your-api-key'")
        print("  export OPNSENSE_API_SECRET='your-api-secret'")
        print("  export OPENVPN_PORT='1194'  # Optional, defaults to 1194")
        print("  python verify_openvpn_firewall.py")
        sys.exit(1)

    print(f"Connecting to OPNsense: {host}")
    print(f"Checking OpenVPN port: {openvpn_port}")

    # Initialize API clients
    firewall_api = FirewallAPI(host, api_key, api_secret, verify_ssl)
    diag_api = DiagnosticsAPI(host, api_key, api_secret, verify_ssl)
    interfaces_api = InterfacesAPI(host, api_key, api_secret, verify_ssl)

    # Run verification checks
    results = {}
    results['rules'] = check_firewall_rules(firewall_api, openvpn_port)
    results['wan_ip'] = get_wan_ip(interfaces_api)
    results['logs'] = check_firewall_logs(diag_api, openvpn_port)
    results['states'] = check_active_connections(diag_api, openvpn_port)
    results['routes'] = check_routing_table(diag_api)

    # Print summary
    print_summary(results)


if __name__ == '__main__':
    main()
