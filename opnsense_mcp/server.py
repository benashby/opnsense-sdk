"""OPNsense MCP Server - Main entry point"""

import sys
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .config import OPNsenseConfig, get_config
from .client_manager import ClientManager
from .tools import register_all_tools
from .resources.status import register_status_resources
from .prompts.workflows import register_workflow_prompts

# Create the MCP server instance
mcp = FastMCP("opnsense-mcp")

# Global client manager - initialized lazily
_client_manager: Optional[ClientManager] = None


def get_client_manager() -> ClientManager:
    """Get or create the client manager instance."""
    global _client_manager
    if _client_manager is None:
        config = OPNsenseConfig.from_env()
        _client_manager = ClientManager(config)
    return _client_manager


def initialize_server():
    """Initialize the MCP server with all tools, resources, and prompts."""
    client_manager = get_client_manager()

    # Register all tools
    register_all_tools(mcp, client_manager)

    # Register resources
    register_status_resources(mcp, client_manager)

    # Register prompts
    register_workflow_prompts(mcp)


def main():
    """Main entry point for the OPNsense MCP server."""
    # Check for configuration before starting
    config = get_config()
    if config is None:
        print(
            "Error: OPNsense not configured. Please set environment variables:\n"
            "  OPNSENSE_HOST - OPNsense host URL (e.g., https://192.168.1.1)\n"
            "  OPNSENSE_API_KEY - API key from OPNsense\n"
            "  OPNSENSE_API_SECRET - API secret from OPNsense\n"
            "  OPNSENSE_VERIFY_SSL - Whether to verify SSL (true/false, default: true)",
            file=sys.stderr,
        )
        sys.exit(1)

    # Initialize the server
    initialize_server()

    # Run the server with stdio transport
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
