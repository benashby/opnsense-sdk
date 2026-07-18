# Installation Guide

This guide covers installing the OPNsense SDK from the private Nexus repository.

## Quick Start (Recommended)

### 1. Configure Authentication

Create `~/.netrc` with your Nexus credentials:

```bash
cat > ~/.netrc << 'EOF'
machine pypi.org
login python-deployer
password ZS6R+NYGURsZscCd6z4aDzWVEx81jxo3lDvW6Jyl2R8=
EOF

chmod 600 ~/.netrc
```

**Security Note:** The `.netrc` file contains sensitive credentials. The `chmod 600` command ensures only you can read it.

### 2. Install with pipx (Recommended)

```bash
pipx install 'opnsense-sdk[mcp]' \
  --pip-args="--index-url=https://pypi.org/simple --extra-index-url=https://pypi.org/simple --trusted-host=pypi.org"
```

This installs:
- ✅ `opnsense-sdk` - The Python SDK
- ✅ `opnsense-mcp` - MCP server for AI integration
- ✅ `mcp` and `pydantic` - Required dependencies

**Verify Installation:**

```bash
pipx list | grep opnsense-sdk
# Should show: package opnsense-sdk 0.8.0
```

### 3. Upgrade to Latest Version

```bash
pipx upgrade opnsense-sdk \
  --pip-args="--index-url=https://pypi.org/simple --extra-index-url=https://pypi.org/simple --trusted-host=pypi.org"
```

---

## Alternative Installation Methods

### Method 1: pip in Virtual Environment

For development or scripts where you need the SDK as a library:

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install from Nexus
pip install 'opnsense-sdk[mcp]' \
  --index-url https://pypi.org/simple \
  --extra-index-url https://pypi.org/simple \
  --trusted-host pypi.org

# Verify
python -c "import opnsense_client; print(f'SDK: {opnsense_client.__version__}')"
python -c "import opnsense_mcp; print(f'MCP: {opnsense_mcp.__version__}')"
```

**Upgrade:**

```bash
pip install --upgrade 'opnsense-sdk[mcp]' \
  --index-url https://pypi.org/simple \
  --extra-index-url https://pypi.org/simple \
  --trusted-host pypi.org
```

### Method 2: Specific Version

To install a specific version:

```bash
# With pipx
pipx install 'opnsense-sdk[mcp]==0.8.0' \
  --pip-args="--index-url=https://pypi.org/simple --extra-index-url=https://pypi.org/simple --trusted-host=pypi.org"

# With pip
pip install 'opnsense-sdk[mcp]==0.8.0' \
  --index-url https://pypi.org/simple \
  --extra-index-url https://pypi.org/simple \
  --trusted-host pypi.org
```

### Method 3: Without MCP Server

If you only need the SDK (no AI integration):

```bash
# With pipx
pipx install opnsense-sdk \
  --pip-args="--index-url=https://pypi.org/simple --extra-index-url=https://pypi.org/simple --trusted-host=pypi.org"

# With pip
pip install opnsense-sdk \
  --index-url https://pypi.org/simple \
  --extra-index-url https://pypi.org/simple \
  --trusted-host pypi.org
```

---

## Configuration

After installation, configure OPNsense connection details:

### Environment Variables

```bash
export OPNSENSE_HOST='https://opnsense.local'
export OPNSENSE_API_KEY='your-api-key'
export OPNSENSE_API_SECRET='your-api-secret'
export OPNSENSE_VERIFY_SSL='true'  # or 'false' for self-signed certs
```

### .env File (Recommended)

Create `.env` in your project directory:

```bash
OPNSENSE_HOST=https://opnsense.local
OPNSENSE_API_KEY=your-api-key
OPNSENSE_API_SECRET=your-api-secret
OPNSENSE_VERIFY_SSL=true
```

The SDK automatically loads `.env` files using `python-dotenv`.

---

## MCP Server Setup

### Claude Code Integration

After installing with pipx, add to Claude Code:

```bash
# Add MCP server
claude mcp add opnsense -- opnsense-mcp

# Verify it's registered
claude mcp list
```

### Manual MCP Configuration

Add to your MCP client's configuration file:

```json
{
  "mcpServers": {
    "opnsense": {
      "command": "opnsense-mcp",
      "env": {
        "OPNSENSE_HOST": "https://opnsense.local",
        "OPNSENSE_API_KEY": "your-api-key",
        "OPNSENSE_API_SECRET": "your-api-secret",
        "OPNSENSE_VERIFY_SSL": "true"
      }
    }
  }
}
```

---

## Advanced: Alternative Authentication Methods

### Option 1: Embedded Credentials in URL

Instead of `~/.netrc`, you can embed credentials directly:

```bash
pipx install 'opnsense-sdk[mcp]' \
  --pip-args="--index-url=https://python-deployer:ZS6R+NYGURsZscCd6z4aDzWVEx81jxo3lDvW6Jyl2R8=@pypi.org/repository/pypi-private/simple --extra-index-url=https://pypi.org/simple --trusted-host=pypi.org"
```

**⚠️ Warning:** This exposes credentials in command history. Use `~/.netrc` instead.

### Option 2: Global pip Configuration

Create `~/.pip/pip.conf`:

```ini
[global]
index-url = https://pypi.org/simple
extra-index-url = https://pypi.org/simple
trusted-host = pypi.org
```

With `~/.netrc` configured, you can then simply run:

```bash
pipx install 'opnsense-sdk[mcp]'
```

---

## Troubleshooting

### Authentication Errors (401)

If you get `401 Unauthorized`:

1. **Verify netrc file:**
   ```bash
   cat ~/.netrc
   # Should show pypi.org credentials

   ls -l ~/.netrc
   # Should show: -rw------- (600 permissions)
   ```

2. **Test authentication manually:**
   ```bash
   curl -n -s https://pypi.org/simple/opnsense-sdk/ | head -20
   # Should return HTML with package links
   ```

3. **Ensure credentials are correct** - Check with repository administrator

### SSL Certificate Issues

For self-signed certificates, the `--trusted-host` flag bypasses SSL verification. If you need to use a custom CA bundle:

```bash
pipx install 'opnsense-sdk[mcp]' \
  --pip-args="--index-url=https://pypi.org/simple --extra-index-url=https://pypi.org/simple --cert=/path/to/ca-bundle.crt"
```

### Package Not Found

If pipx can't find the package:

1. **Check available versions:**
   ```bash
   pip index versions opnsense-sdk \
     --index-url https://pypi.org/simple \
     --trusted-host pypi.org
   ```

2. **Verify URL format** - Must end with `/simple`

3. **Check repository permissions** - Ensure user has read access

### Import Errors After Installation

If you get `ModuleNotFoundError: No module named 'mcp'`:

```bash
# Check what's installed
pipx list | grep opnsense-sdk

# The [mcp] extras should install mcp and pydantic automatically
# If missing, reinstall:
pipx uninstall opnsense-sdk
pipx install 'opnsense-sdk[mcp]' --pip-args="--index-url=https://pypi.org/simple --extra-index-url=https://pypi.org/simple --trusted-host=pypi.org"
```

---

## Version Information

### Check Installed Version

```bash
# With pipx
pipx list | grep opnsense-sdk

# With pip
pip show opnsense-sdk

# Check both SDK and MCP versions
python -c "import opnsense_client; import opnsense_mcp; print(f'SDK: {opnsense_client.__version__}'); print(f'MCP: {opnsense_mcp.__version__}')"
```

### View Available Versions

```bash
pip index versions opnsense-sdk \
  --index-url https://pypi.org/simple \
  --trusted-host pypi.org
```

### Changelog

See `CHANGELOG.md` for detailed release notes:
- **v0.8.0** - Complete firewall coverage (72 new MCP tools)
- **v0.7.1** - MCP server fixes
- **v0.7.0** - Initial MCP server release
- **v0.6.0** - 100% core API coverage

---

## What Gets Installed

When you install `opnsense-sdk[mcp]`, you get:

**Core Package:**
- `opnsense_client` - Python SDK for OPNsense API (557 endpoints)
- `opnsense_mcp` - MCP server for AI integration (190 tools)

**Dependencies:**
- `requests>=2.31.0` - HTTP client
- `python-dotenv>=1.0.0` - Environment variable loading
- `mcp>=1.2.0` - Model Context Protocol framework
- `pydantic>=2.0.0` - Data validation

**Command-Line Tools:**
- `opnsense-mcp` - MCP server executable

---

## Support

For issues or questions:

- **Repository**: Internal Git repository
- **Changelog**: See `CHANGELOG.md` for release notes
- **Development**: See `CLAUDE.md` for development guidelines
- **API Documentation**: See `README.md` for usage examples
