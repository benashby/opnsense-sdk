# OPNsense SDK Examples

Canonical examples demonstrating the OPNsense SDK. These examples are well-organized, non-overlapping, and based on real-world usage.

## Setup

All examples require these environment variables:

```bash
export OPNSENSE_HOST='https://opnsense.example.com'
export OPNSENSE_API_KEY='your-api-key'
export OPNSENSE_API_SECRET='your-api-secret'
export OPNSENSE_VERIFY_SSL='false'  # Optional, defaults to true
```

Or create a `.env` file in the project root:

```bash
OPNSENSE_HOST=https://opnsense.example.com
OPNSENSE_API_KEY=your-api-key
OPNSENSE_API_SECRET=your-api-secret
OPNSENSE_VERIFY_SSL=false
```

## Examples

### 01_quickstart.py
**The simplest example to get started**

Lists basic information from your OPNsense instance:
- OpenVPN instances
- Active VPN sessions
- Firewall rules

Perfect for verifying your API credentials work.

```bash
python examples/01_quickstart.py
```

---

### 02_openvpn_client_package.py
**Generate OpenVPN client packages**

Complete workflow for generating VPN client packages with certificates:
- Discovers available instances, certificates, and IPs
- Auto-selects when only one option exists
- Generates a `.zip` package with configuration and certificates

Output: `/tmp/opnsense-vpn-{username}-{timestamp}.zip`

```bash
python examples/02_openvpn_client_package.py
```

**Package contents:**
- `client.ovpn` - Configuration file
- `ca.crt`, `client.crt`, `client.key` - Certificates
- `ta.key` - TLS authentication key (if configured)
- `README.txt` - Connection instructions

---

### 03_firewall_rules.py
**Manage firewall rules**

Demonstrates the complete firewall rule workflow:
- List existing rules
- Add new rules (e.g., OpenVPN port 1194)
- Update rule descriptions
- Delete rules
- Apply changes

```bash
python examples/03_firewall_rules.py
```

**Example usage:**
```python
firewall.filter.add_rule({
    "interface": "wan",
    "protocol": "UDP",
    "destination_port": "1194"
})
```

---

### 04_openvpn_service.py
**Monitor and control OpenVPN service**

Service management operations:
- List active sessions with connection details
- View configured routes
- List all instances and their status
- Start/stop/restart service (commented for safety)

```bash
python examples/04_openvpn_service.py
```

---

### 05_diagnostics.py
**System diagnostics and monitoring**

Comprehensive diagnostics:
- System information
- Firewall states and statistics
- ARP table
- Routing table
- Interface configuration
- Network testing (ping, traceroute, DNS lookup)

```bash
python examples/05_diagnostics.py
```

---

### 06_interfaces.py
**Network interface management**

Interface operations:
- List all interfaces with details
- VLANs
- Virtual IPs (VIPs)
- Bridges
- Reload interfaces

```bash
python examples/06_interfaces.py
```

---

### 07_firewall_aliases.py
**Firewall alias management**

Manage firewall aliases (IP/port groups):
- Search and list aliases
- Create new aliases
- Update alias content
- Delete aliases
- View alias content in runtime

```bash
python examples/07_firewall_aliases.py
```

---

## Recommended Learning Path

1. **Start with** `01_quickstart.py` to verify your setup
2. **Try** `04_openvpn_service.py` to see what's running
3. **Generate** a VPN package with `02_openvpn_client_package.py`
4. **Learn** firewall management with `03_firewall_rules.py`
5. **Explore** advanced topics: diagnostics, interfaces, aliases

## Archive

The `_archive/` folder contains old examples that were redundant or replaced. These are kept for reference but are not maintained.

## Contributing

When adding new examples:
- Use numbered prefixes (01_, 02_, etc.) for ordering
- Include comprehensive docstrings
- Add environment variable requirements
- Show both success and error handling
- Keep examples focused on one topic
- Update this README

## Support

- Documentation: See project README.md and CLAUDE.md
- Issues: https://github.com/anthropics/opnsense-sdk/issues
