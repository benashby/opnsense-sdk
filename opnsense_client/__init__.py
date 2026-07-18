"""OPNsense API Client"""

from .client import OPNsenseClient
from .openvpn import (
    ClientOverwritesAPI,
    ExportAPI,
    InstancesAPI,
    ServiceAPI,
    OpenVPNAPI
)
from .auth import (
    GroupAPI,
    PrivAPI,
    UserAPI,
    AuthAPI
)
from .firewall import FirewallAPI
from .diagnostics import DiagnosticsAPI
from .interfaces import InterfacesAPI
from .ipsec import IPSecAPI
from .wireguard import WireGuardAPI
from .unbound import UnboundAPI
from .kea import KeaAPI
from .routing import RoutingAPI
from .ids import IDSAPI
from .trafficshaper import TrafficShaperAPI
from .captiveportal import CaptivePortalAPI
from .ntpd import NTPDAPI
from .syslog import SyslogAPI
from .monit import MonitAPI
from .radvd import RADVDAPI
from .dhcprelay import DHCPRelayAPI
from .firmware import FirmwareAPI
from .trust import TrustAPI
from .cron import CronAPI
from .dnsmasq import DNSMasqAPI
from .hostdiscovery import HostDiscoveryAPI

__version__ = "0.11.0"

__all__ = [
    "OPNsenseClient",
    "ClientOverwritesAPI",
    "ExportAPI",
    "InstancesAPI",
    "ServiceAPI",
    "OpenVPNAPI",
    "GroupAPI",
    "PrivAPI",
    "UserAPI",
    "AuthAPI",
    "FirewallAPI",
    "DiagnosticsAPI",
    "InterfacesAPI",
    "IPSecAPI",
    "WireGuardAPI",
    "UnboundAPI",
    "KeaAPI",
    "RoutingAPI",
    "IDSAPI",
    "TrafficShaperAPI",
    "CaptivePortalAPI",
    "NTPDAPI",
    "SyslogAPI",
    "MonitAPI",
    "RADVDAPI",
    "DHCPRelayAPI",
    "FirmwareAPI",
    "TrustAPI",
    "CronAPI",
    "DNSMasqAPI",
    "HostDiscoveryAPI"
]
