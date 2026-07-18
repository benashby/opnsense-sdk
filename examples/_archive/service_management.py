#!/usr/bin/env python3
"""Example for OpenVPN service management"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from opnsense_client import OpenVPNAPI
from dotenv import load_dotenv

load_dotenv()


def main():
    api = OpenVPNAPI(
        host=os.getenv('OPNSENSE_HOST'),
        api_key=os.getenv('OPNSENSE_API_KEY'),
        api_secret=os.getenv('OPNSENSE_API_SECRET'),
        verify_ssl=os.getenv('OPNSENSE_VERIFY_SSL', 'True').lower() == 'true'
    )

    print("=" * 60)
    print("OpenVPN Service Management Example")
    print("=" * 60)

    # Search sessions
    print("\n1. Searching active sessions...")
    try:
        sessions = api.service.search_sessions()
        print(f"   Found sessions: {sessions}")
    except Exception as e:
        print(f"   Error: {e}")

    # Search routes
    print("\n2. Searching routes...")
    try:
        routes = api.service.search_routes()
        print(f"   Found routes: {routes}")
    except Exception as e:
        print(f"   Error: {e}")

    # Uncomment these if you want to actually restart/reconfigure
    # WARNING: These will affect your running OpenVPN service!

    # print("\n3. Reconfiguring OpenVPN service...")
    # try:
    #     result = api.service.reconfigure()
    #     print(f"   Result: {result}")
    # except Exception as e:
    #     print(f"   Error: {e}")

    # print("\n4. Restarting OpenVPN service...")
    # try:
    #     result = api.service.restart_service()
    #     print(f"   Result: {result}")
    # except Exception as e:
    #     print(f"   Error: {e}")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
