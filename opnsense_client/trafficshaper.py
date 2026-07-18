"""OPNsense Traffic Shaper API wrapper"""

from typing import Optional, Dict, Any
from .client import OPNsenseClient


class PipeController:
    """Pipe Controller - Traffic shaper pipe management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trafficshaper/settings'

    def search_pipe(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search traffic shaper pipes"""
        if search_data:
            return self.client.post(f'{self.base}/searchPipe', json=search_data)
        return self.client.get(f'{self.base}/searchPipe')

    def get_pipe(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get pipe details"""
        endpoint = f'{self.base}/getPipe'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_pipe(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new pipe"""
        return self.client.post(f'{self.base}/addPipe', json=data)

    def set_pipe(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update pipe"""
        return self.client.post(f'{self.base}/setPipe/{uuid}', json=data)

    def del_pipe(self, uuid: str) -> Dict[str, Any]:
        """Delete pipe"""
        return self.client.post(f'{self.base}/delPipe/{uuid}')

    def toggle_pipe(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle pipe enabled/disabled"""
        endpoint = f'{self.base}/togglePipe/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)


class QueueController:
    """Queue Controller - Traffic shaper queue management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trafficshaper/settings'

    def search_queue(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search traffic shaper queues"""
        if search_data:
            return self.client.post(f'{self.base}/searchQueue', json=search_data)
        return self.client.get(f'{self.base}/searchQueue')

    def get_queue(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get queue details"""
        endpoint = f'{self.base}/getQueue'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_queue(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new queue"""
        return self.client.post(f'{self.base}/addQueue', json=data)

    def set_queue(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update queue"""
        return self.client.post(f'{self.base}/setQueue/{uuid}', json=data)

    def del_queue(self, uuid: str) -> Dict[str, Any]:
        """Delete queue"""
        return self.client.post(f'{self.base}/delQueue/{uuid}')

    def toggle_queue(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle queue enabled/disabled"""
        endpoint = f'{self.base}/toggleQueue/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)


class RuleController:
    """Rule Controller - Traffic shaper rule management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trafficshaper/settings'

    def search_rule(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search traffic shaper rules"""
        if search_data:
            return self.client.post(f'{self.base}/searchRule', json=search_data)
        return self.client.get(f'{self.base}/searchRule')

    def get_rule(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """Get rule details"""
        endpoint = f'{self.base}/getRule'
        if uuid:
            endpoint += f'/{uuid}'
        return self.client.get(endpoint)

    def add_rule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new rule"""
        return self.client.post(f'{self.base}/addRule', json=data)

    def set_rule(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update rule"""
        return self.client.post(f'{self.base}/setRule/{uuid}', json=data)

    def del_rule(self, uuid: str) -> Dict[str, Any]:
        """Delete rule"""
        return self.client.post(f'{self.base}/delRule/{uuid}')

    def toggle_rule(self, uuid: str, enabled: Optional[bool] = None) -> Dict[str, Any]:
        """Toggle rule enabled/disabled"""
        endpoint = f'{self.base}/toggleRule/{uuid}'
        if enabled is not None:
            endpoint += f'/{int(enabled)}'
        return self.client.post(endpoint)


class SettingsController:
    """Settings Controller - Traffic shaper configuration"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trafficshaper/settings'

    def get(self) -> Dict[str, Any]:
        """Get all traffic shaper settings"""
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Set traffic shaper settings"""
        return self.client.post(f'{self.base}/set', json=data)


class ServiceController:
    """Service Controller - Traffic shaper service control"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trafficshaper/service'

    def reconfigure(self) -> Dict[str, Any]:
        """Apply the saved configuration (regenerate dnctl.conf and reload dummynet)"""
        return self.client.post(f'{self.base}/reconfigure')

    def flushreload(self) -> Dict[str, Any]:
        """Flush all pipes/queues/rules and reload from configuration"""
        return self.client.post(f'{self.base}/flushreload')

    def statistics(self) -> Dict[str, Any]:
        """Retrieve live traffic shaper statistics"""
        return self.client.get(f'{self.base}/statistics')


class TrafficShaperAPI:
    """Main Traffic Shaper API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Traffic Shaper API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.pipe = PipeController(self.client)
        self.queue = QueueController(self.client)
        self.rule = RuleController(self.client)
        self.settings = SettingsController(self.client)
        self.service = ServiceController(self.client)
