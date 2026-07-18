#!/usr/bin/env python3
"""Example for managing OpenVPN instances"""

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
    print("OpenVPN Instance Management Example")
    print("=" * 60)

    # Generate a key
    print("\n1. Generating a secret key...")
    try:
        key_result = api.instances.generate_key('secret')
        print(f"   Response: {key_result}")
    except Exception as e:
        print(f"   Error: {e}")

    # Note: Add, set, delete, and toggle operations would go here
    # These typically require specific data payloads based on your setup

    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
