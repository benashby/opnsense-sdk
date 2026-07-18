"""Utilities for OPNsense MCP Server"""

from .errors import handle_sdk_error, OPNsenseError, ConfigurationError, ConnectionError
from .validators import (
    FirewallRuleInput,
    AliasInput,
    UserInput,
    GroupInput,
    VPNInstanceInput,
)

__all__ = [
    "handle_sdk_error",
    "OPNsenseError",
    "ConfigurationError",
    "ConnectionError",
    "FirewallRuleInput",
    "AliasInput",
    "UserInput",
    "GroupInput",
    "VPNInstanceInput",
]
