"""Configuration management for OPNsense MCP Server"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class OPNsenseConfig:
    """Configuration for connecting to OPNsense API"""

    host: str
    api_key: str
    api_secret: str
    verify_ssl: bool = True

    @classmethod
    def from_env(cls) -> "OPNsenseConfig":
        """
        Load configuration from environment variables.

        Environment variables:
            OPNSENSE_HOST: OPNsense host URL (e.g., https://192.168.1.1)
            OPNSENSE_API_KEY: API key from OPNsense
            OPNSENSE_API_SECRET: API secret from OPNsense
            OPNSENSE_VERIFY_SSL: Whether to verify SSL (default: true)

        Returns:
            OPNsenseConfig instance

        Raises:
            ValueError: If required environment variables are missing
        """
        host = os.environ.get("OPNSENSE_HOST")
        api_key = os.environ.get("OPNSENSE_API_KEY")
        api_secret = os.environ.get("OPNSENSE_API_SECRET")
        verify_ssl_str = os.environ.get("OPNSENSE_VERIFY_SSL", "true")

        missing = []
        if not host:
            missing.append("OPNSENSE_HOST")
        if not api_key:
            missing.append("OPNSENSE_API_KEY")
        if not api_secret:
            missing.append("OPNSENSE_API_SECRET")

        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}. "
                "Please set OPNSENSE_HOST, OPNSENSE_API_KEY, and OPNSENSE_API_SECRET."
            )

        verify_ssl = verify_ssl_str.lower() in ("true", "1", "yes")

        return cls(
            host=host,
            api_key=api_key,
            api_secret=api_secret,
            verify_ssl=verify_ssl,
        )

    def is_configured(self) -> bool:
        """Check if all required configuration is present"""
        return bool(self.host and self.api_key and self.api_secret)


def get_config() -> Optional[OPNsenseConfig]:
    """
    Get configuration from environment, returning None if not configured.

    Returns:
        OPNsenseConfig if environment is configured, None otherwise
    """
    try:
        return OPNsenseConfig.from_env()
    except ValueError:
        return None
