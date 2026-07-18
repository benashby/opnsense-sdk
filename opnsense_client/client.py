"""Base OPNsense API Client"""

import requests
from typing import Optional, Dict, Any
import urllib3


class OPNsenseClient:
    """Base client for OPNsense API interactions"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize OPNsense API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.host = host.rstrip('/')
        self.api_key = api_key
        self.api_secret = api_secret
        self.verify_ssl = verify_ssl

        if not verify_ssl:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        self.session = requests.Session()
        self.session.auth = (api_key, api_secret)
        self.session.verify = verify_ssl

    def _build_url(self, endpoint: str) -> str:
        """Build full API URL from endpoint"""
        endpoint = endpoint.lstrip('/')
        if not endpoint.startswith('api/'):
            endpoint = f'api/{endpoint}'
        return f'{self.host}/{endpoint}'

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Make GET request to OPNsense API

        Args:
            endpoint: API endpoint (e.g., 'openvpn/service/search_sessions')
            params: Optional query parameters

        Returns:
            JSON response as dictionary
        """
        url = self._build_url(endpoint)
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()

    def post(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make POST request to OPNsense API

        Args:
            endpoint: API endpoint
            data: Optional form data
            json: Optional JSON payload

        Returns:
            JSON response as dictionary
        """
        url = self._build_url(endpoint)
        response = self.session.post(url, data=data, json=json)
        response.raise_for_status()
        return response.json()

    def delete(self, endpoint: str) -> Dict[str, Any]:
        """
        Make DELETE request to OPNsense API

        Args:
            endpoint: API endpoint

        Returns:
            JSON response as dictionary
        """
        url = self._build_url(endpoint)
        response = self.session.delete(url)
        response.raise_for_status()
        return response.json()
