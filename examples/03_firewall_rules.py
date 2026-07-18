#!/usr/bin/env python3
"""
Firewall Rules Management

This example demonstrates how to manage firewall rules using the OPNsense SDK.
Shows a complete workflow for creating an OpenVPN firewall rule.

Setup:
    export OPNSENSE_HOST='https://opnsense.example.com'
    export OPNSENSE_API_KEY='your-api-key'
    export OPNSENSE_API_SECRET='your-api-secret'
    export OPNSENSE_VERIFY_SSL='false'

Usage:
    python examples/03_firewall_rules.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from opnsense_client import FirewallAPI


def list_rules(firewall):
    """List existing firewall rules"""
    print("\nCurrent firewall rules (first 10):")
    print("-" * 70)

    rules = firewall.filter.search_rule({'rowCount': 10})

    for rule in rules.get('rows', []):
        print(f"  • {rule.get('description', 'N/A')}")
        print(f"    Interface: {rule.get('interface', 'N/A')}")
        print(f"    Protocol: {rule.get('protocol', 'N/A')}")
        print(f"    Destination: {rule.get('destination', 'N/A')}:{rule.get('destination_port', 'any')}")
        print(f"    Enabled: {rule.get('enabled', 'N/A')}")
        print(f"    UUID: {rule.get('uuid', 'N/A')}")
        print()


def filter_rules_by_interface(firewall, interface='wan'):
    """
    Demonstrate new explicit parameter filtering (v0.11.0).

    Shows how to filter rules by interface using the new explicit parameters
    instead of the legacy dict style.
    """
    print(f"\nFiltering firewall rules by interface: {interface}")
    print("-" * 70)

    # NEW in v0.11.0: Use explicit parameters
    rules = firewall.filter.search_rule(interface=interface, row_count=100)

    # Alternative: Legacy dict style (still supported)
    # rules = firewall.filter.search_rule({'interface': interface, 'rowCount': 100})

    print(f"Found {rules.get('rowCount', 0)} rules on {interface} interface:")
    for rule in rules.get('rows', []):
        print(f"  • {rule.get('description', 'N/A')} ({rule.get('uuid', 'N/A')})")


def show_all_rules_without_pagination(firewall):
    """
    Demonstrate show_all parameter (v0.11.0).

    The show_all parameter disables pagination and returns all rules
    in a single response.
    """
    print("\nFetching all rules without pagination:")
    print("-" * 70)

    # NEW in v0.11.0: Use show_all parameter
    rules = firewall.filter.search_rule(show_all=True)

    total = rules.get('rowCount', 0)
    print(f"Total rules in firewall: {total}")
    print(f"Rules returned in response: {len(rules.get('rows', []))}")

    # Note: This is useful for one-time exports or full backups
    # For large rulesets, consider using pagination instead


def add_openvpn_rule(firewall, server_ip, port='1194'):
    """
    Add a firewall rule to allow OpenVPN traffic.

    Creates a firewall rule for OpenVPN on a specific WAN IP address.
    """
    print(f"\nAdding OpenVPN firewall rule for {server_ip}:{port}...")
    print("-" * 70)

    rule_data = {
        "enabled": "1",
        "interface": "wan",
        "direction": "in",
        "ipprotocol": "inet",
        "protocol": "UDP",
        "source_net": "any",
        "destination_net": server_ip,
        "destination_port": port,
        "description": f"OpenVPN Remote Access - {server_ip}:{port}"
    }

    try:
        result = firewall.filter.add_rule(rule_data)

        if 'uuid' in result:
            rule_uuid = result['uuid']
            print(f"✓ Rule created successfully!")
            print(f"  UUID: {rule_uuid}")

            # Apply the changes
            print("\nApplying firewall changes...")
            apply_result = firewall.filter.apply()
            print(f"✓ Applied: {apply_result.get('status', 'OK')}")

            return rule_uuid
        else:
            print(f"✗ Rule creation failed: {result}")
            return None

    except Exception as e:
        print(f"✗ Error: {e}")
        return None


def update_rule(firewall, rule_uuid, new_description):
    """Update an existing rule"""
    print(f"\nUpdating rule {rule_uuid}...")
    print("-" * 70)

    update_data = {
        "description": new_description
    }

    try:
        result = firewall.filter.set_rule(rule_uuid, update_data)
        print(f"✓ Rule updated: {result}")

        # Apply changes
        firewall.filter.apply()
        print(f"✓ Changes applied")

    except Exception as e:
        print(f"✗ Error: {e}")


def delete_rule(firewall, rule_uuid):
    """Delete a firewall rule"""
    print(f"\nDeleting rule {rule_uuid}...")
    print("-" * 70)

    try:
        result = firewall.filter.del_rule(rule_uuid)
        print(f"✓ Rule deleted: {result}")

        # Apply changes
        firewall.filter.apply()
        print(f"✓ Changes applied")

    except Exception as e:
        print(f"✗ Error: {e}")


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
    print("Firewall Rules Management Example")
    print("=" * 70)

    # Initialize API
    firewall = FirewallAPI(host, api_key, api_secret, verify_ssl)

    # Example 1: List existing rules
    list_rules(firewall)

    # Example 1a: Filter rules by interface (NEW in v0.11.0)
    print("\n" + "=" * 70)
    print("Example: Filter rules by interface (v0.11.0 feature)")
    print("=" * 70)
    filter_rules_by_interface(firewall, 'wan')

    # Example 1b: Get all rules without pagination (NEW in v0.11.0)
    print("\n" + "=" * 70)
    print("Example: Get all rules without pagination (v0.11.0 feature)")
    print("=" * 70)
    show_all_rules_without_pagination(firewall)

    # Example 2: Add a new rule (like we did today)
    print("\n" + "=" * 70)
    print("Example: Add OpenVPN firewall rule")
    print("=" * 70)

    # Use a test IP (you can change this)
    test_server_ip = "192.0.2.100"  # RFC 5737 documentation IP
    rule_uuid = add_openvpn_rule(firewall, test_server_ip)

    if rule_uuid:
        # Example 3: Update the rule
        print("\n" + "=" * 70)
        print("Example: Update rule description")
        print("=" * 70)
        update_rule(firewall, rule_uuid, f"OpenVPN - UPDATED - {test_server_ip}")

        # Example 4: Delete the rule (cleanup)
        print("\n" + "=" * 70)
        print("Example: Delete rule (cleanup)")
        print("=" * 70)
        response = input(f"\nDelete test rule {rule_uuid}? (yes/no): ")
        if response.lower() == 'yes':
            delete_rule(firewall, rule_uuid)
        else:
            print(f"Keeping rule. You can delete it later with UUID: {rule_uuid}")

    print("\n" + "=" * 70)
    print("Done!")
    print("=" * 70)
    print("\nKey Takeaways:")
    print("  • Always call apply() after making changes")
    print("  • Use savepoint() for safety before risky changes")
    print("  • Stage specific files rather than using 'git add .'")
    print("=" * 70)

    return 0


if __name__ == '__main__':
    sys.exit(main())
