"""Pydantic models for validating MCP tool inputs"""

from typing import Optional, List
from pydantic import BaseModel, Field


class FirewallRuleInput(BaseModel):
    """Input validation for firewall rule creation/update"""

    enabled: bool = Field(default=True, description="Whether the rule is enabled")
    action: str = Field(
        default="pass",
        description="Rule action: pass, block, or reject",
        pattern="^(pass|block|reject)$",
    )
    interface: str = Field(description="Interface name (e.g., wan, lan, opt1)")
    direction: str = Field(
        default="in",
        description="Traffic direction: in or out",
        pattern="^(in|out)$",
    )
    ipprotocol: str = Field(
        default="inet",
        description="IP protocol version: inet (IPv4), inet6 (IPv6), or inet46 (both)",
        pattern="^(inet|inet6|inet46)$",
    )
    protocol: Optional[str] = Field(
        default=None,
        description="Protocol: tcp, udp, icmp, or any",
    )
    source_net: Optional[str] = Field(
        default="any",
        description="Source network/address (e.g., 192.168.1.0/24, any)",
    )
    source_port: Optional[str] = Field(
        default=None,
        description="Source port or range (e.g., 80, 80-443)",
    )
    destination_net: Optional[str] = Field(
        default="any",
        description="Destination network/address",
    )
    destination_port: Optional[str] = Field(
        default=None,
        description="Destination port or range",
    )
    description: Optional[str] = Field(
        default=None,
        description="Rule description",
    )
    log: bool = Field(default=False, description="Enable logging for this rule")

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format"""
        rule = {
            "rule": {
                "enabled": "1" if self.enabled else "0",
                "action": self.action,
                "interface": self.interface,
                "direction": self.direction,
                "ipprotocol": self.ipprotocol,
                "log": "1" if self.log else "0",
            }
        }
        if self.protocol:
            rule["rule"]["protocol"] = self.protocol
        if self.source_net:
            rule["rule"]["source_net"] = self.source_net
        if self.source_port:
            rule["rule"]["source_port"] = self.source_port
        if self.destination_net:
            rule["rule"]["destination_net"] = self.destination_net
        if self.destination_port:
            rule["rule"]["destination_port"] = self.destination_port
        if self.description:
            rule["rule"]["description"] = self.description
        return rule


class AliasInput(BaseModel):
    """Input validation for alias creation/update"""

    name: str = Field(
        description="Alias name (alphanumeric, underscores allowed)",
        pattern="^[a-zA-Z][a-zA-Z0-9_]*$",
        min_length=1,
        max_length=32,
    )
    type: str = Field(
        default="host",
        description="Alias type: host, network, port, url, geoip",
        pattern="^(host|network|port|url|geoip|urltable|networkgroup|mac|external|dynipv6host)$",
    )
    content: str = Field(
        description="Alias content - IP addresses, networks, ports separated by newlines or commas"
    )
    description: Optional[str] = Field(
        default=None,
        description="Alias description",
    )
    enabled: bool = Field(default=True, description="Whether the alias is enabled")

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format"""
        return {
            "alias": {
                "enabled": "1" if self.enabled else "0",
                "name": self.name,
                "type": self.type,
                "content": self.content,
                "description": self.description or "",
            }
        }


class UserInput(BaseModel):
    """Input validation for user creation/update"""

    username: str = Field(
        description="Username",
        min_length=1,
        max_length=32,
    )
    password: Optional[str] = Field(
        default=None,
        description="User password (required for new users)",
    )
    full_name: Optional[str] = Field(
        default=None,
        description="Full name",
    )
    email: Optional[str] = Field(
        default=None,
        description="Email address",
    )
    groups: Optional[List[str]] = Field(
        default=None,
        description="List of group names to assign",
    )
    disabled: bool = Field(default=False, description="Whether the user is disabled")

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format"""
        user = {
            "user": {
                "name": self.username,
                "disabled": "1" if self.disabled else "0",
            }
        }
        if self.password:
            user["user"]["password"] = self.password
        if self.full_name:
            user["user"]["descr"] = self.full_name
        if self.email:
            user["user"]["email"] = self.email
        if self.groups:
            user["user"]["group"] = ",".join(self.groups)
        return user


class GroupInput(BaseModel):
    """Input validation for group creation/update"""

    name: str = Field(
        description="Group name",
        min_length=1,
        max_length=32,
    )
    description: Optional[str] = Field(
        default=None,
        description="Group description",
    )
    members: Optional[List[str]] = Field(
        default=None,
        description="List of usernames to include in group",
    )

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format"""
        group = {
            "group": {
                "name": self.name,
            }
        }
        if self.description:
            group["group"]["description"] = self.description
        if self.members:
            group["group"]["member"] = ",".join(self.members)
        return group


class VPNInstanceInput(BaseModel):
    """Input validation for VPN instance creation/update"""

    role: str = Field(
        description="Instance role: server or client",
        pattern="^(server|client)$",
    )
    description: str = Field(
        description="Instance description",
    )
    enabled: bool = Field(default=True, description="Whether the instance is enabled")
    protocol: str = Field(
        default="udp",
        description="Protocol: udp or tcp",
        pattern="^(udp|tcp|udp4|udp6|tcp4|tcp6)$",
    )
    port: int = Field(
        default=1194,
        description="Port number",
        ge=1,
        le=65535,
    )
    dev_mode: str = Field(
        default="tun",
        description="Device mode: tun or tap",
        pattern="^(tun|tap)$",
    )

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format"""
        return {
            "instance": {
                "enabled": "1" if self.enabled else "0",
                "role": self.role,
                "description": self.description,
                "proto": self.protocol,
                "port": str(self.port),
                "dev_mode": self.dev_mode,
            }
        }


class PortForwardInput(BaseModel):
    """Input validation for port forwarding rules"""

    enabled: bool = Field(default=True, description="Whether the rule is enabled")
    interface: str = Field(
        default="wan",
        description="Interface to receive traffic on",
    )
    protocol: str = Field(
        default="tcp",
        description="Protocol: tcp, udp, or tcp/udp",
        pattern="^(tcp|udp|tcp/udp)$",
    )
    external_port: str = Field(
        description="External port or range (e.g., 80, 80-443)",
    )
    target_ip: str = Field(
        description="Target internal IP address",
    )
    target_port: str = Field(
        description="Target port or range",
    )
    description: Optional[str] = Field(
        default=None,
        description="Rule description",
    )

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format for DNAT"""
        return {
            "rule": {
                "enabled": "1" if self.enabled else "0",
                "interface": self.interface,
                "protocol": self.protocol,
                "src_port": self.external_port,
                "dst": self.target_ip,
                "dst_port": self.target_port,
                "description": self.description or "",
            }
        }


class WireGuardPeerInput(BaseModel):
    """Input validation for WireGuard peer configuration"""

    name: str = Field(description="Peer name")
    public_key: str = Field(description="Peer's public key")
    allowed_ips: str = Field(
        description="Allowed IPs (comma-separated CIDR notation)",
    )
    endpoint: Optional[str] = Field(
        default=None,
        description="Peer endpoint (host:port) for clients",
    )
    preshared_key: Optional[str] = Field(
        default=None,
        description="Optional preshared key for extra security",
    )
    keepalive: Optional[int] = Field(
        default=None,
        description="Keepalive interval in seconds",
        ge=0,
        le=65535,
    )
    enabled: bool = Field(default=True, description="Whether the peer is enabled")

    def to_api_format(self) -> dict:
        """Convert to OPNsense API format"""
        peer = {
            "client": {
                "enabled": "1" if self.enabled else "0",
                "name": self.name,
                "pubkey": self.public_key,
                "tunneladdress": self.allowed_ips,
            }
        }
        if self.endpoint:
            peer["client"]["serveraddress"] = self.endpoint
        if self.preshared_key:
            peer["client"]["psk"] = self.preshared_key
        if self.keepalive is not None:
            peer["client"]["keepalive"] = str(self.keepalive)
        return peer
