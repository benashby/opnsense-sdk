"""OPNsense MCP Server - Model Context Protocol server for OPNsense firewall management"""

__version__ = "0.8.0"

from .server import mcp, main
from .config import OPNsenseConfig
from .client_manager import ClientManager

__all__ = [
    "mcp",
    "main",
    "OPNsenseConfig",
    "ClientManager",
]
