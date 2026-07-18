# Setting Up OPNsense MCP Server with Claude Code

This guide explains how to set up the OPNsense MCP (Model Context Protocol) server for use with Claude Code on any machine.

## Prerequisites

- Python 3.9+ with `pipx` installed
- Access to the private Nexus PyPI repository at `pypi.org`
- OPNsense firewall with API access enabled
- OPNsense API key and secret

## Installation

### 1. Install pipx (if not already installed)

```bash
# On Arch Linux
sudo pacman -S python-pipx

# On Ubuntu/Debian
sudo apt install pipx

# On macOS
brew install pipx

# Initialize pipx paths
pipx ensurepath
```

### 2. Install the OPNsense SDK with MCP support

The package is hosted on a private Nexus repository. You'll need credentials for the `python-deployer` user (or another authorized user).

```bash
# Replace NEXUS_PASSWORD with your actual password
pipx install "opnsense-sdk[mcp]" \
  --pip-args="--index-url https://pypi.org/simple --extra-index-url https://python-deployer:NEXUS_PASSWORD@pypi.org/repository/pypi-private/simple"
```

If you use `gopass` for secret management:

```bash
NEXUS_PASS=$(gopass show websites/pypi.org/python-deployer | head -1) && \
pipx install "opnsense-sdk[mcp]" \
  --pip-args="--index-url https://pypi.org/simple --extra-index-url https://python-deployer:${NEXUS_PASS}@pypi.org/repository/pypi-private/simple"
```

### 3. Verify installation

```bash
which opnsense-mcp
# Should output: ~/.local/bin/opnsense-mcp
```

## Configuring Claude Code

### Option 1: Project-local configuration (recommended for sensitive credentials)

This keeps the MCP server configuration private to you within a specific project directory.

```bash
# Navigate to your project directory
cd /path/to/your/project

# Add the MCP server with local scope
claude mcp add opnsense --scope local -- opnsense-mcp
```

Then set the environment variables:

```bash
# Add environment variables
claude mcp add-json opnsense --scope local '{
  "command": "opnsense-mcp",
  "args": [],
  "env": {
    "OPNSENSE_HOST": "https://your-opnsense-host.com",
    "OPNSENSE_API_KEY": "your-api-key",
    "OPNSENSE_API_SECRET": "your-api-secret",
    "OPNSENSE_VERIFY_SSL": "true"
  }
}'
```

### Option 2: User-global configuration

If you want the MCP server available across all projects:

```bash
claude mcp add opnsense --scope user -- opnsense-mcp

# Or with full configuration:
claude mcp add-json opnsense --scope user '{
  "command": "opnsense-mcp",
  "args": [],
  "env": {
    "OPNSENSE_HOST": "https://your-opnsense-host.com",
    "OPNSENSE_API_KEY": "your-api-key",
    "OPNSENSE_API_SECRET": "your-api-secret",
    "OPNSENSE_VERIFY_SSL": "true"
  }
}'
```

### Option 3: Project-shared configuration

If you want to share the MCP configuration with your team (stored in `.mcp.json`):

```bash
claude mcp add opnsense --scope project -- opnsense-mcp
```

**Note:** Be careful not to commit API secrets to version control. Consider using environment variables from your shell instead:

```json
{
  "mcpServers": {
    "opnsense": {
      "command": "opnsense-mcp",
      "args": [],
      "env": {}
    }
  }
}
```

Then set the environment variables in your shell profile:

```bash
export OPNSENSE_HOST="https://your-opnsense-host.com"
export OPNSENSE_API_KEY="your-api-key"
export OPNSENSE_API_SECRET="your-api-secret"
export OPNSENSE_VERIFY_SSL="true"
```

## Getting OPNsense API Credentials

1. Log in to your OPNsense web interface
2. Navigate to **System > Access > Users**
3. Edit your user (or create a dedicated API user)
4. Scroll down to **API keys**
5. Click the **+** button to generate a new API key
6. Save the key and secret securely (the secret is only shown once)

**Important:** The API user needs appropriate privileges. For full MCP functionality, assign the user to a group with firewall, VPN, and system administration privileges.

## Verifying the Setup

1. Restart Claude Code (or run `claude` in a new terminal)
2. Check MCP server status:

```bash
claude mcp list
```

3. Test with a simple command in Claude:

```
List the firewall rules
```

## Available Tools

The MCP server provides **118 tools** across 8 modules:

| Module | Tools | Description |
|--------|-------|-------------|
| Firewall | 22 | Rule management, aliases, quick block |
| Auth | 15 | User/group management, API keys |
| OpenVPN | 17 | VPN instance and session management |
| Interfaces | 17 | VLANs, VIPs, bridges |
| WireGuard | 14 | Server and peer management |
| Routing | 11 | Static routes, gateways |
| Diagnostics | 17 | Ping, traceroute, ARP, states |
| System | 5 | Firmware, certificates |

## Workflow Prompts

The MCP server includes guided workflow prompts:

- `firewall-rule` - Step-by-step firewall rule creation
- `port-forward` - Port forwarding setup
- `vpn-client` - VPN client configuration
- `troubleshoot` - Network troubleshooting
- `block-country` - GeoIP blocking
- `user-management` - User and API key management

## Troubleshooting

### MCP server fails to start

Check that environment variables are set:

```bash
echo $OPNSENSE_HOST
echo $OPNSENSE_API_KEY
```

### Connection errors

1. Verify the OPNsense host is reachable
2. Check SSL certificate validity (set `OPNSENSE_VERIFY_SSL=false` for self-signed certs)
3. Verify API credentials are correct

### "Module not found" errors

Reinstall the package with MCP dependencies:

```bash
pipx uninstall opnsense-sdk
pipx install "opnsense-sdk[mcp]" --pip-args="..."
```

## Updating

To update to the latest version:

```bash
NEXUS_PASS=$(gopass show websites/pypi.org/python-deployer | head -1) && \
pipx upgrade opnsense-sdk --pip-args="--extra-index-url https://python-deployer:${NEXUS_PASS}@pypi.org/repository/pypi-private/simple"
```

## Security Considerations

- Store API credentials securely (use environment variables or a secrets manager)
- Use a dedicated API user with minimal required privileges
- Consider using `--scope local` to keep credentials out of shared configuration files
- The MCP server has full access to your OPNsense API - treat it accordingly
