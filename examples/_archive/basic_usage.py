#!/usr/bin/env python3
"""Basic usage example for OPNsense OpenVPN API"""

import os
import sys
from pathlib import Path

# Add parent directory to path for local imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from opnsense_client import OpenVPNAPI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def main():
    # Initialize API client
    api = OpenVPNAPI(
        host=os.getenv('OPNSENSE_HOST'),
        api_key=os.getenv('OPNSENSE_API_KEY'),
        api_secret=os.getenv('OPNSENSE_API_SECRET'),
        verify_ssl=os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'
    )

    print("=" * 60)
    print("OPNsense OpenVPN API - Basic Usage Example")
    print("=" * 60)

    # Example 1: Search active sessions
    print("\n1. Searching active OpenVPN sessions...")
    try:
        sessions = api.service.search_sessions()
        print(f"   Response: {sessions}")
    except Exception as e:
        print(f"   Error: {e}")

    # Example 2: Search routes
    print("\n2. Searching OpenVPN routes...")
    try:
        routes = api.service.search_routes()
        print(f"   Response: {routes}")
    except Exception as e:
        print(f"   Error: {e}")

    # Example 3: Get export templates
    print("\n3. Getting export templates...")
    try:
        templates = api.export.get_templates()
        print(f"   Response: {templates}")
    except Exception as e:
        print(f"   Error: {e}")

    # Example 4: Get providers
    print("\n4. Getting VPN providers...")
    try:
        providers = api.export.get_providers()
        print(f"   Response: {providers}")
    except Exception as e:
        print(f"   Error: {e}")

    print("\n" + "=" * 60)
    print("Done!")
    print("=" * 60)


if __name__ == '__main__':
    main()
