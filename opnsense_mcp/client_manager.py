"""Client manager for OPNsense SDK API clients"""

from typing import Optional

from opnsense_client import (
    OPNsenseClient,
    FirewallAPI,
    AuthAPI,
    OpenVPNAPI,
    DiagnosticsAPI,
    InterfacesAPI,
    WireGuardAPI,
    RoutingAPI,
    FirmwareAPI,
    TrustAPI,
)

from .config import OPNsenseConfig


class ClientManager:
    """
    Manages OPNsense SDK client instances with lazy initialization.

    This class provides a single point of access to all SDK API clients,
    creating them on demand and caching them for reuse.
    """

    def __init__(self, config: OPNsenseConfig):
        """
        Initialize the client manager.

        Args:
            config: OPNsense configuration with connection details
        """
        self.config = config
        self._base_client: Optional[OPNsenseClient] = None
        self._firewall: Optional[FirewallAPI] = None
        self._auth: Optional[AuthAPI] = None
        self._openvpn: Optional[OpenVPNAPI] = None
        self._diagnostics: Optional[DiagnosticsAPI] = None
        self._interfaces: Optional[InterfacesAPI] = None
        self._wireguard: Optional[WireGuardAPI] = None
        self._routing: Optional[RoutingAPI] = None
        self._firmware: Optional[FirmwareAPI] = None
        self._trust: Optional[TrustAPI] = None

    def _get_client_args(self) -> dict:
        """Get common arguments for API client initialization"""
        return {
            "host": self.config.host,
            "api_key": self.config.api_key,
            "api_secret": self.config.api_secret,
            "verify_ssl": self.config.verify_ssl,
        }

    @property
    def base_client(self) -> OPNsenseClient:
        """Get the base OPNsense client for direct API calls"""
        if self._base_client is None:
            self._base_client = OPNsenseClient(**self._get_client_args())
        return self._base_client

    @property
    def firewall(self) -> FirewallAPI:
        """Get the Firewall API client"""
        if self._firewall is None:
            self._firewall = FirewallAPI(**self._get_client_args())
        return self._firewall

    @property
    def auth(self) -> AuthAPI:
        """Get the Auth API client"""
        if self._auth is None:
            self._auth = AuthAPI(**self._get_client_args())
        return self._auth

    @property
    def openvpn(self) -> OpenVPNAPI:
        """Get the OpenVPN API client"""
        if self._openvpn is None:
            self._openvpn = OpenVPNAPI(**self._get_client_args())
        return self._openvpn

    @property
    def diagnostics(self) -> DiagnosticsAPI:
        """Get the Diagnostics API client"""
        if self._diagnostics is None:
            self._diagnostics = DiagnosticsAPI(**self._get_client_args())
        return self._diagnostics

    @property
    def interfaces(self) -> InterfacesAPI:
        """Get the Interfaces API client"""
        if self._interfaces is None:
            self._interfaces = InterfacesAPI(**self._get_client_args())
        return self._interfaces

    @property
    def wireguard(self) -> WireGuardAPI:
        """Get the WireGuard API client"""
        if self._wireguard is None:
            self._wireguard = WireGuardAPI(**self._get_client_args())
        return self._wireguard

    @property
    def routing(self) -> RoutingAPI:
        """Get the Routing API client"""
        if self._routing is None:
            self._routing = RoutingAPI(**self._get_client_args())
        return self._routing

    @property
    def firmware(self) -> FirmwareAPI:
        """Get the Firmware API client"""
        if self._firmware is None:
            self._firmware = FirmwareAPI(**self._get_client_args())
        return self._firmware

    @property
    def trust(self) -> TrustAPI:
        """Get the Trust (certificates) API client"""
        if self._trust is None:
            self._trust = TrustAPI(**self._get_client_args())
        return self._trust
