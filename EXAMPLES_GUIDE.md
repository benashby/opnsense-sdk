# OpenVPN Client Package Generator Examples

This guide explains the three OpenVPN client package generator scripts available in the `examples/` directory.

## Overview

All three scripts generate professional OpenVPN client packages, but serve different purposes:

| Script | Purpose | User Interaction | Use Case |
|--------|---------|------------------|----------|
| `generate_client_package_complete.py` | **Recommended** - Complete workflow with discovery | Interactive + Auto | Production use |
| `generate_ovpn_package.py` | Simple interactive generator | Interactive | Quick manual generation |
| `test_client_package_generator.py` | Automated validation | Auto-select | Testing/CI |

## Setup

All scripts require the same environment variables:

```bash
export OPNSENSE_HOST='https://opnsense.example.com'
export OPNSENSE_API_KEY='your-api-key'
export OPNSENSE_API_SECRET='your-api-secret'
export OPNSENSE_VERIFY_SSL='false'  # Optional, defaults to true
```

## 1. Complete Generator (Recommended) ⭐

**File:** `examples/generate_client_package_complete.py`

**Features:**
- ✅ Comprehensive discovery of instances, certificates, and interfaces
- ✅ Auto-selection when only one option exists
- ✅ Interactive selection for multiple options
- ✅ Smart interface selection (prefers LAN by default)
- ✅ Package validation and verification
- ✅ Detailed progress reporting

**Usage:**
```bash
python examples/generate_client_package_complete.py
```

**Example Output:**
```
============================================================
  STEP 1: Discover OpenVPN Instances
============================================================

Found 1 OpenVPN instance(s):
1. Remote VPN Access
   UUID: b4326f7e-7f90-40bb-b435-9cc47f4b9834
   Role: server
   Protocol: udp4

[... discovery continues ...]

✅ All steps completed successfully!

📦 Package ready: /tmp/opnsense-vpn-username-20260130-152626.zip
```

## 2. Simple Interactive Generator

**File:** `examples/generate_ovpn_package.py`

**Features:**
- ✅ Interactive selection for all options
- ✅ Simple workflow
- ✅ Good for quick manual package generation

**Usage:**
```bash
python examples/generate_ovpn_package.py
```

## 3. Automated Test Script

**File:** `examples/test_client_package_generator.py`

**Features:**
- ✅ Fully automated testing
- ✅ Auto-selects when possible
- ✅ Validates package contents
- ✅ Comprehensive output for debugging
- ✅ Exit codes for CI/CD

**Usage:**
```bash
# Set environment variables
export OPNSENSE_HOST='https://opnsense.example.com'
export OPNSENSE_API_KEY='your-key'
export OPNSENSE_API_SECRET='your-secret'

# Run test
python examples/test_client_package_generator.py

# Check exit code
echo $?  # 0 = success, 1 = failure
```

**Auto-Selection Logic:**
- If only 1 OpenVPN instance → auto-select
- If only 1 user certificate → auto-select
- If LAN IP exists (192.168.1.x) → auto-select
- Otherwise → prompt for selection

## Generated Package

All scripts generate identical package structure:

```
opnsense-vpn-username-20260130-152626.zip
├── client.ovpn       # OpenVPN configuration (external references)
├── ca.crt            # CA certificate (PEM)
├── client.crt        # Client certificate (PEM)
├── client.key        # Private key (PEM)
└── README.txt        # Platform-specific instructions
```

### Package Contents

**client.ovpn** - Configuration file using external references:
```
client
dev tun
proto udp
remote 192.168.1.1 1194
...
ca ca.crt
cert client.crt
key client.key
```

**Certificates** - PEM format for maximum compatibility:
- `ca.crt` - Certificate Authority certificate
- `client.crt` - Client certificate  
- `client.key` - Private key (keep secure!)

**README.txt** - Instructions for:
- Windows (OpenVPN GUI)
- macOS (Tunnelblick)
- Linux (command line)
- iOS/Android (OpenVPN Connect)

## Troubleshooting

### Missing Environment Variables
```
❌ Error: Missing environment variables!

Required:
  export OPNSENSE_HOST='https://opnsense.example.com'
  export OPNSENSE_API_KEY='your-api-key'
  export OPNSENSE_API_SECRET='your-api-secret'
```

**Solution:** Set all required environment variables before running.

### No Instances Found
```
❌ No OpenVPN instances found!
```

**Solution:** Create an OpenVPN server instance in OPNsense first.

### No Certificates Found
```
❌ No user certificates found!
```

**Solution:** Create a user certificate in OPNsense System → Trust → Certificates.

### ModuleNotFoundError
```
ModuleNotFoundError: No module named 'opnsense_client'
```

**Solution:**
```bash
# Option 1: Install the package
pip install .

# Option 2: Set PYTHONPATH
export PYTHONPATH=/path/to/opnsense-sdk:$PYTHONPATH
```

## API Methods Used

### OpenVPN API
- `instances.search()` - List OpenVPN instances
- `instances.get(uuid)` - Get instance configuration

### Trust API
- `cert.search()` - List all certificates (filter by is_user='1')
- `cert.get(uuid)` - Get certificate with PEM data
- `ca.search()` - List Certificate Authorities
- `ca.get(uuid)` - Get CA certificate with PEM data

### Interfaces API
- `overview.interfaces_info(details=True)` - Get all interfaces with IPs

### Packager
- `OVPNPackager.create_client_package()` - Generate zip package

## Advanced Usage

### Custom Server Address

Override auto-selection:

```python
from opnsense_client import OpenVPNAPI, TrustAPI
from opnsense_client.ovpn_packager import OVPNPackager

openvpn = OpenVPNAPI(host, key, secret, verify_ssl=False)
trust = TrustAPI(host, key, secret, verify_ssl=False)

packager = OVPNPackager(openvpn, trust)
zip_path = packager.create_client_package(
    instance_uuid='...',
    cert_uuid='...',
    server_address='vpn.example.com',  # Custom address
    client_name='john-laptop'           # Custom name
)
```

### Integration with CI/CD

```bash
#!/bin/bash
# ci-test.sh

set -e  # Exit on error

export OPNSENSE_HOST="${CI_OPNSENSE_HOST}"
export OPNSENSE_API_KEY="${CI_API_KEY}"
export OPNSENSE_API_SECRET="${CI_API_SECRET}"
export OPNSENSE_VERIFY_SSL='false'

# Run test
python examples/test_client_package_generator.py

# Verify package was created
if [ -f /tmp/opnsense-vpn-*.zip ]; then
    echo "✅ Package generated successfully"
    exit 0
else
    echo "❌ Package generation failed"
    exit 1
fi
```

## Security Notes

1. **Never commit credentials** - Use environment variables or secrets management
2. **Secure generated packages** - Contains private keys
3. **Verify SSL in production** - Only disable for testing
4. **Rotate certificates regularly** - Revoke compromised certs immediately
5. **Use strong API credentials** - Generate in OPNsense with limited scope

## See Also

- [CLAUDE.md](CLAUDE.md) - Project overview and development guide
- [README.md](README.md) - Installation and usage
- OPNsense API Documentation: https://docs.opnsense.org/development/api/
