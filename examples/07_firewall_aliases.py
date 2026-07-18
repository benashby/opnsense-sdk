#!/usr/bin/env python3
"""
Alias Utility Demo - Runtime alias management

This script demonstrates how to:
1. List all aliases
2. View alias contents
3. Add entries to aliases
4. Flush alias tables
5. Find references to aliases
6. Update bogon database
"""

import os
import sys
from dotenv import load_dotenv
from opnsense_client import FirewallAPI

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
    firewall = FirewallAPI(host, api_key, api_secret, verify_ssl)

    print("=== OPNsense Alias Utility Demo ===\n")

    # 1. List all aliases
    print("1. Listing all aliases:")
    print("-" * 60)
    aliases = firewall.alias_util.aliases()
    if aliases.get('rows'):
        for alias in aliases['rows']:
            print(f"  - {alias.get('name')}: {alias.get('type')} ({alias.get('description', 'No description')})")
    else:
        print("  No aliases found")
    print()

    # 2. Get first alias name for demo
    if aliases.get('rows'):
        demo_alias = aliases['rows'][0].get('name')

        print(f"2. Viewing contents of alias '{demo_alias}':")
        print("-" * 60)
        contents = firewall.alias_util.list(demo_alias)
        if contents.get('rows'):
            for entry in contents['rows']:
                print(f"  - {entry}")
        else:
            print(f"  Alias '{demo_alias}' is empty")
        print()

        # 3. Find references
        print(f"3. Finding references to alias '{demo_alias}':")
        print("-" * 60)
        references = firewall.alias_util.find_references({'alias': demo_alias})
        if references.get('references'):
            for ref in references['references']:
                print(f"  - Used in: {ref.get('type')} - {ref.get('description')}")
        else:
            print(f"  No references found for '{demo_alias}'")
        print()

    # 4. Update bogon database
    print("4. Updating bogon database:")
    print("-" * 60)
    result = firewall.alias_util.update_bogons()
    print(f"  Status: {result.get('status', 'Unknown')}")
    print()

    # 5. Demonstrate alias table search
    print("5. Searching for network aliases:")
    print("-" * 60)
    network_aliases = firewall.alias.search_item({'type': 'network'})
    if network_aliases.get('rows'):
        for alias in network_aliases['rows']:
            print(f"  - {alias.get('name')}: {alias.get('content', 'N/A')}")
            print(f"    Description: {alias.get('description', 'None')}")
    else:
        print("  No network aliases found")
    print()

    print("=== Demo Complete ===")

if __name__ == "__main__":
    main()
