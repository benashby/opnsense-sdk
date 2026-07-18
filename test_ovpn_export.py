#!/usr/bin/env python3
"""Test OPNsense OpenVPN export functionality"""

from opnsense_client import OpenVPNAPI, InterfacesAPI
import json
import os

# Credentials (set these in your environment)
HOST = os.environ.get("OPNSENSE_HOST", "https://opnsense.example.com")
API_KEY = os.environ.get("OPNSENSE_API_KEY", "")
API_SECRET = os.environ.get("OPNSENSE_API_SECRET", "")

def main():
    print("=" * 80)
    print("Testing OPNsense OpenVPN Export Functionality")
    print("=" * 80)

    # Initialize APIs
    openvpn = OpenVPNAPI(HOST, API_KEY, API_SECRET, verify_ssl=False)
    interfaces = InterfacesAPI(HOST, API_KEY, API_SECRET, verify_ssl=False)

    # Step 1: Find "Remote VPN Connection" instance
    print("\n[1] Searching for OpenVPN instances...")
    instances = openvpn.instances.search()
    print(f"Raw response: {json.dumps(instances, indent=2)}")

    # Look for "Remote VPN" instance
    target_instance = None
    if 'rows' in instances:
        for instance in instances['rows']:
            print(f"  - Found: {instance.get('description', 'N/A')} (UUID: {instance.get('uuid', 'N/A')})")
            if 'Remote VPN' in instance.get('description', ''):
                target_instance = instance
                print(f"    ✓ MATCH! This is our target instance")

    if not target_instance:
        print("❌ Could not find 'Remote VPN' instance")
        return

    vpnid = target_instance.get('uuid')
    print(f"\n✓ Found target instance UUID: {vpnid}")

    # Step 2: Get detailed instance configuration
    print(f"\n[2] Getting detailed configuration for instance {vpnid}...")
    instance_details = openvpn.instances.get(vpnid)
    print(json.dumps(instance_details, indent=2))

    # Step 3: Get accounts (users/certificates) for this instance
    print(f"\n[3] Getting accounts for OpenVPN instance...")
    accounts = openvpn.export.get_accounts(vpnid)
    print(f"Accounts response: {json.dumps(accounts, indent=2)}")

    # Look for "gcp" or "k8s" or "k3s" user
    target_cert = None
    if isinstance(accounts, dict):
        for key, account in accounts.items():
            account_name = str(account.get('name', account.get('description', account)))
            print(f"  - Account: {account_name} (Ref: {key})")
            if 'gcp' in account_name.lower() or 'k8s' in account_name.lower() or 'k3s' in account_name.lower():
                target_cert = key
                print(f"    ✓ MATCH! This looks like the gcp/k8s/k3s user")

    if not target_cert:
        print("⚠ Could not find 'gcp/k8s/k3s' user, using first available account...")
        if isinstance(accounts, dict) and accounts:
            target_cert = list(accounts.keys())[0]
            print(f"  Using: {target_cert}")
        else:
            print("❌ No accounts available!")
            print("Available accounts structure:", accounts)

    # Step 4: Get WAN IP
    print("\n[4] Getting WAN interface IP...")
    wan_info = interfaces.overview.get_interface('wan')
    print(f"WAN info: {json.dumps(wan_info, indent=2)}")

    # Step 5: Download the .ovpn configuration
    print(f"\n[5] Downloading .ovpn configuration...")
    print(f"  VPN ID: {vpnid}")
    print(f"  Cert Ref: {target_cert}")

    try:
        ovpn_config = openvpn.export.download_config(vpnid, target_cert)
        print("\n" + "=" * 80)
        print("SUCCESS! Generated .ovpn file content:")
        print("=" * 80)
        print(ovpn_config)
        print("=" * 80)

        # Save to file
        output_file = "test_client.ovpn"
        with open(output_file, 'w') as f:
            f.write(str(ovpn_config))
        print(f"\n✓ Saved to {output_file}")

    except Exception as e:
        print(f"❌ Error downloading config: {e}")
        import traceback
        traceback.print_exc()

    # Step 6: Get templates and providers for reference
    print("\n[6] Getting available templates and providers...")
    try:
        templates = openvpn.export.get_templates()
        print(f"Templates: {json.dumps(templates, indent=2)}")
    except Exception as e:
        print(f"Templates error: {e}")

    try:
        providers = openvpn.export.get_providers()
        print(f"Providers: {json.dumps(providers, indent=2)}")
    except Exception as e:
        print(f"Providers error: {e}")

if __name__ == "__main__":
    main()
