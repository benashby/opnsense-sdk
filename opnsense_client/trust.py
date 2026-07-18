"""OPNsense Trust (Certificate) API wrapper"""

from typing import Dict, Any, Optional
from .client import OPNsenseClient


class CertController:
    """Cert Controller - Certificate management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trust/cert'

    def search(self) -> Dict[str, Any]:
        """Search certificates"""
        return self.client.get(f'{self.base}/search')

    def get(self, uuid: str) -> Dict[str, Any]:
        """Get certificate details"""
        return self.client.get(f'{self.base}/get/{uuid}')

    def upload(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Upload certificate"""
        return self.client.post(f'{self.base}/upload', json=data)

    def raw_dump(self, uuid: str) -> Dict[str, Any]:
        """
        Get certificate and private key in PEM format

        Args:
            uuid: Certificate UUID

        Returns:
            Dictionary containing PEM-encoded certificate and private key
        """
        return self.client.get(f'{self.base}/raw_dump/{uuid}')

    def user_list(self) -> Dict[str, Any]:
        """
        List all users with associated certificates

        Returns:
            Dictionary of users with certificate information
        """
        return self.client.get(f'{self.base}/user_list')

    def generate_file(self, uuid: str, file_type: str = 'crt') -> Dict[str, Any]:
        """
        Generate certificate file in specified format

        Args:
            uuid: Certificate UUID
            file_type: File type to generate ('crt', 'key', 'p12')

        Returns:
            Dictionary containing generated file data
        """
        return self.client.post(f'{self.base}/generate_file/{uuid}/{file_type}')

    def ca_info(self, caref: Optional[str] = None) -> Dict[str, Any]:
        """
        Get Certificate Authority information

        Args:
            caref: Optional CA reference ID

        Returns:
            Dictionary containing CA information
        """
        if caref:
            return self.client.get(f'{self.base}/ca_info/{caref}')
        return self.client.get(f'{self.base}/ca_info')

    def ca_list(self) -> Dict[str, Any]:
        """
        List all Certificate Authorities

        Returns:
            Dictionary of available CAs
        """
        return self.client.get(f'{self.base}/ca_list')

    def add(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create new certificate

        Args:
            data: Certificate configuration data

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/add', json=data)

    def set(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update existing certificate

        Args:
            uuid: Certificate UUID
            data: Updated certificate configuration

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/set/{uuid}', json=data)

    def del_cert(self, uuid: str) -> Dict[str, Any]:
        """
        Delete certificate

        Args:
            uuid: Certificate UUID

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/del/{uuid}')


class CaController:
    """CA Controller - Certificate Authority management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trust/ca'

    def raw_dump(self, uuid: str) -> Dict[str, Any]:
        """
        Get CA certificate in PEM format

        Args:
            uuid: CA UUID

        Returns:
            Dictionary containing PEM-encoded CA certificate
        """
        return self.client.get(f'{self.base}/raw_dump/{uuid}')

    def ca_list(self) -> Dict[str, Any]:
        """
        List all Certificate Authorities

        Returns:
            Dictionary of available CAs
        """
        return self.client.get(f'{self.base}/ca_list')

    def ca_info(self, caref: str) -> Dict[str, Any]:
        """
        Get Certificate Authority information

        Args:
            caref: CA reference ID

        Returns:
            Dictionary containing CA details
        """
        return self.client.get(f'{self.base}/ca_info/{caref}')

    def generate_file(self, uuid: str, file_type: str = 'crt') -> Dict[str, Any]:
        """
        Generate CA file in specified format

        Args:
            uuid: CA UUID
            file_type: File type to generate ('crt')

        Returns:
            Dictionary containing generated file data
        """
        return self.client.post(f'{self.base}/generate_file/{uuid}/{file_type}')

    def search(self, search_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search Certificate Authorities

        Args:
            search_data: Optional search filters

        Returns:
            Dictionary containing search results
        """
        if search_data:
            return self.client.post(f'{self.base}/search', json=search_data)
        return self.client.get(f'{self.base}/search')

    def get(self, uuid: Optional[str] = None) -> Dict[str, Any]:
        """
        Get CA details

        Args:
            uuid: Optional CA UUID (returns all if not specified)

        Returns:
            Dictionary containing CA configuration
        """
        if uuid:
            return self.client.get(f'{self.base}/get/{uuid}')
        return self.client.get(f'{self.base}/get')

    def add(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create new Certificate Authority

        Args:
            data: CA configuration data

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/add', json=data)

    def set(self, uuid: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update existing Certificate Authority

        Args:
            uuid: CA UUID
            data: Updated CA configuration

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/set/{uuid}', json=data)

    def del_ca(self, uuid: str) -> Dict[str, Any]:
        """
        Delete Certificate Authority

        Args:
            uuid: CA UUID

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/del/{uuid}')


class CrlController:
    """CRL Controller - Certificate Revocation List management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trust/crl'

    def get(self, caref: str) -> Dict[str, Any]:
        """
        Get Certificate Revocation List details

        Args:
            caref: CA reference ID

        Returns:
            Dictionary containing CRL configuration
        """
        return self.client.get(f'{self.base}/get/{caref}')

    def raw_dump(self, caref: str) -> Dict[str, Any]:
        """
        Get CRL in PEM format

        Args:
            caref: CA reference ID

        Returns:
            Dictionary containing PEM-encoded CRL
        """
        return self.client.get(f'{self.base}/raw_dump/{caref}')

    def search(self) -> Dict[str, Any]:
        """
        Search Certificate Revocation Lists

        Returns:
            Dictionary containing search results
        """
        return self.client.get(f'{self.base}/search')

    def set(self, caref: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update Certificate Revocation List

        Args:
            caref: CA reference ID
            data: Updated CRL configuration

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/set/{caref}', json=data)

    def del_crl(self, caref: str) -> Dict[str, Any]:
        """
        Delete Certificate Revocation List

        Args:
            caref: CA reference ID

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/del/{caref}')

    def get_ocsp_info_data(self, caref: str) -> Dict[str, Any]:
        """
        Get OCSP information data

        Args:
            caref: CA reference ID

        Returns:
            Dictionary containing OCSP information
        """
        return self.client.get(f'{self.base}/get_ocsp_info_data/{caref}')


class SettingsController:
    """Settings Controller - Trust settings management"""

    def __init__(self, client: OPNsenseClient):
        self.client = client
        self.base = 'trust/settings'

    def get(self) -> Dict[str, Any]:
        """
        Get trust settings

        Returns:
            Dictionary containing trust settings
        """
        return self.client.get(f'{self.base}/get')

    def set(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update trust settings

        Args:
            data: Updated trust settings

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/set', json=data)

    def reconfigure(self) -> Dict[str, Any]:
        """
        Reconfigure trust settings

        Returns:
            Dictionary containing operation result
        """
        return self.client.post(f'{self.base}/reconfigure')


class TrustAPI:
    """Main Trust API wrapper"""

    def __init__(
        self,
        host: str,
        api_key: str,
        api_secret: str,
        verify_ssl: bool = True
    ):
        """
        Initialize Trust API client

        Args:
            host: OPNsense host URL (e.g., https://192.168.1.1)
            api_key: API key from OPNsense
            api_secret: API secret from OPNsense
            verify_ssl: Whether to verify SSL certificates
        """
        self.client = OPNsenseClient(host, api_key, api_secret, verify_ssl)
        self.cert = CertController(self.client)
        self.ca = CaController(self.client)
        self.crl = CrlController(self.client)
        self.settings = SettingsController(self.client)
