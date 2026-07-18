"""Unit tests for firewall NAT MCP tools

Tests parameter transformation, SDK method calls, and boolean-to-string
conversions for NAT operations (DNAT, SNAT, 1:1 NAT, NPT).
"""

import pytest
from unittest.mock import MagicMock, patch
from typing import Dict, Any


class TestDNATTools:
    """Test port forwarding (DNAT) tools"""

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_dnat_add_rule_parameter_mapping(self, mock_client_manager):
        """Test that firewall_dnat_add_rule correctly maps parameters to SDK format"""
        from opnsense_mcp.tools.firewall_nat import firewall_dnat_add_rule

        # Mock the SDK client
        mock_dnat = MagicMock()
        mock_client_manager.firewall.dnat = mock_dnat
        mock_dnat.add_rule.return_value = {"uuid": "test-uuid", "result": "saved"}

        # Call the MCP tool
        result = firewall_dnat_add_rule(
            interface="wan",
            protocol="tcp",
            destination_port="443",
            redirect_target_ip="192.168.1.10",
            redirect_target_port="80",
            description="Test forward",
            enabled=True,
            log=False,
        )

        # Verify SDK was called with correct structure
        mock_dnat.add_rule.assert_called_once()
        call_args = mock_dnat.add_rule.call_args[0][0]

        # Check nested dict structure
        assert "rule" in call_args
        rule = call_args["rule"]

        # Verify parameter mapping
        assert rule["interface"] == "wan"
        assert rule["protocol"] == "tcp"
        assert rule["destination_port"] == "443"
        assert rule["target"] == "192.168.1.10"
        assert rule["local-port"] == "80"
        assert rule["description"] == "Test forward"

        # Verify boolean to string conversion
        assert rule["enabled"] == "1"
        assert rule["log"] == "0"

        # Verify return value passed through
        assert result["uuid"] == "test-uuid"

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_dnat_toggle_rule_inverted_logic(self, mock_client_manager):
        """Test that firewall_dnat_toggle_rule correctly inverts enabled to disabled"""
        from opnsense_mcp.tools.firewall_nat import firewall_dnat_toggle_rule

        # Mock the SDK client
        mock_dnat = MagicMock()
        mock_client_manager.firewall.dnat = mock_dnat
        mock_dnat.toggle_rule.return_value = {"result": "saved"}

        # Enable rule (enabled=True -> disabled=False)
        firewall_dnat_toggle_rule("test-uuid", enabled=True)
        mock_dnat.toggle_rule.assert_called_with("test-uuid", False)

        # Disable rule (enabled=False -> disabled=True)
        firewall_dnat_toggle_rule("test-uuid", enabled=False)
        mock_dnat.toggle_rule.assert_called_with("test-uuid", True)

        # Toggle without parameter (no inversion needed)
        firewall_dnat_toggle_rule("test-uuid")
        mock_dnat.toggle_rule.assert_called_with("test-uuid")

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_dnat_toggle_log_boolean_conversion(self, mock_client_manager):
        """Test that firewall_dnat_toggle_log converts boolean to int"""
        from opnsense_mcp.tools.firewall_nat import firewall_dnat_toggle_log

        # Mock the SDK client
        mock_dnat = MagicMock()
        mock_client_manager.firewall.dnat = mock_dnat
        mock_dnat.toggle_rule_log.return_value = {"result": "saved"}

        # Enable logging (True -> 1)
        firewall_dnat_toggle_log("test-uuid", log=True)
        mock_dnat.toggle_rule_log.assert_called_with("test-uuid", 1)

        # Disable logging (False -> 0)
        firewall_dnat_toggle_log("test-uuid", log=False)
        mock_dnat.toggle_rule_log.assert_called_with("test-uuid", 0)


class TestSNATTools:
    """Test outbound NAT (SNAT) tools"""

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_snat_add_rule_parameter_mapping(self, mock_client_manager):
        """Test that firewall_snat_add_rule correctly maps parameters to SDK format"""
        from opnsense_mcp.tools.firewall_nat import firewall_snat_add_rule

        # Mock the SDK client
        mock_snat = MagicMock()
        mock_client_manager.firewall.source_nat = mock_snat
        mock_snat.add_rule.return_value = {"uuid": "test-uuid", "result": "saved"}

        # Call the MCP tool
        result = firewall_snat_add_rule(
            interface="wan",
            source_net="192.168.1.0/24",
            destination_net="any",
            target_address="203.0.113.50",
            protocol="tcp",
            destination_port="25",
            description="Test SNAT",
            enabled=True,
            log=False,
            static_nat=True,
        )

        # Verify SDK was called with correct structure
        mock_snat.add_rule.assert_called_once()
        call_args = mock_snat.add_rule.call_args[0][0]

        # Check nested dict structure
        assert "rule" in call_args
        rule = call_args["rule"]

        # Verify parameter mapping
        assert rule["interface"] == "wan"
        assert rule["source"] == "192.168.1.0/24"
        assert rule["destination"] == "any"
        assert rule["target"] == "203.0.113.50"
        assert rule["protocol"] == "tcp"
        assert rule["dstport"] == "25"
        assert rule["description"] == "Test SNAT"

        # Verify boolean to string conversion
        assert rule["enabled"] == "1"
        assert rule["log"] == "0"
        assert rule["staticnatport"] == "1"

        # Verify return value passed through
        assert result["uuid"] == "test-uuid"

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_snat_toggle_rule_no_inversion(self, mock_client_manager):
        """Test that firewall_snat_toggle_rule passes enabled directly (no inversion)"""
        from opnsense_mcp.tools.firewall_nat import firewall_snat_toggle_rule

        # Mock the SDK client
        mock_snat = MagicMock()
        mock_client_manager.firewall.source_nat = mock_snat
        mock_snat.toggle_rule.return_value = {"result": "saved"}

        # SNAT uses enabled (not disabled like DNAT)
        firewall_snat_toggle_rule("test-uuid", enabled=True)
        mock_snat.toggle_rule.assert_called_with("test-uuid", True)

        firewall_snat_toggle_rule("test-uuid", enabled=False)
        mock_snat.toggle_rule.assert_called_with("test-uuid", False)


class TestOneToOneTools:
    """Test 1:1 NAT tools"""

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_onetoone_add_rule_parameter_mapping(self, mock_client_manager):
        """Test that firewall_onetoone_add_rule correctly maps parameters to SDK format"""
        from opnsense_mcp.tools.firewall_nat import firewall_onetoone_add_rule

        # Mock the SDK client
        mock_onetoone = MagicMock()
        mock_client_manager.firewall.one_to_one = mock_onetoone
        mock_onetoone.add_rule.return_value = {"uuid": "test-uuid", "result": "saved"}

        # Call the MCP tool
        result = firewall_onetoone_add_rule(
            interface="wan",
            external_ip="203.0.113.50",
            internal_ip="192.168.1.100",
            description="Test 1:1",
            enabled=True,
            log=True,
        )

        # Verify SDK was called with correct structure
        mock_onetoone.add_rule.assert_called_once()
        call_args = mock_onetoone.add_rule.call_args[0][0]

        # Check nested dict structure
        assert "rule" in call_args
        rule = call_args["rule"]

        # Verify parameter mapping
        assert rule["interface"] == "wan"
        assert rule["external"] == "203.0.113.50"
        assert rule["source"] == "192.168.1.100"
        assert rule["destination"] == "any"
        assert rule["description"] == "Test 1:1"

        # Verify boolean to string conversion
        assert rule["enabled"] == "1"
        assert rule["log"] == "1"


class TestNPTTools:
    """Test IPv6 NPT tools"""

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_npt_add_rule_parameter_mapping(self, mock_client_manager):
        """Test that firewall_npt_add_rule correctly maps parameters to SDK format"""
        from opnsense_mcp.tools.firewall_nat import firewall_npt_add_rule

        # Mock the SDK client
        mock_npt = MagicMock()
        mock_client_manager.firewall.npt = mock_npt
        mock_npt.add_rule.return_value = {"uuid": "test-uuid", "result": "saved"}

        # Call the MCP tool
        result = firewall_npt_add_rule(
            interface="wan",
            source_prefix="fd00:1234::/48",
            destination_prefix="2001:db8:abcd::/48",
            description="Test NPT",
            enabled=True,
        )

        # Verify SDK was called with correct structure
        mock_npt.add_rule.assert_called_once()
        call_args = mock_npt.add_rule.call_args[0][0]

        # Check nested dict structure
        assert "rule" in call_args
        rule = call_args["rule"]

        # Verify parameter mapping
        assert rule["interface"] == "wan"
        assert rule["source"] == "fd00:1234::/48"
        assert rule["destination"] == "2001:db8:abcd::/48"
        assert rule["description"] == "Test NPT"

        # Verify boolean to string conversion
        assert rule["enabled"] == "1"


class TestSearchPatterns:
    """Test search/list operations across all NAT types"""

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_dnat_list_rules_with_search(self, mock_client_manager):
        """Test that firewall_dnat_list_rules passes search parameters correctly"""
        from opnsense_mcp.tools.firewall_nat import firewall_dnat_list_rules

        # Mock the SDK client
        mock_dnat = MagicMock()
        mock_client_manager.firewall.dnat = mock_dnat
        mock_dnat.search_rule.return_value = {"rows": [], "rowCount": 0}

        # Search with phrase
        firewall_dnat_list_rules(search_phrase="test", limit=100)

        # Verify search_data structure
        mock_dnat.search_rule.assert_called_once()
        call_args = mock_dnat.search_rule.call_args[0][0]
        assert call_args["searchPhrase"] == "test"
        assert call_args["rowCount"] == 100

    @patch('opnsense_mcp.tools.firewall_nat.client_manager')
    def test_dnat_list_rules_without_search(self, mock_client_manager):
        """Test that firewall_dnat_list_rules works without search phrase"""
        from opnsense_mcp.tools.firewall_nat import firewall_dnat_list_rules

        # Mock the SDK client
        mock_dnat = MagicMock()
        mock_client_manager.firewall.dnat = mock_dnat
        mock_dnat.search_rule.return_value = {"rows": [], "rowCount": 0}

        # List all with default limit
        firewall_dnat_list_rules()

        # Verify search_data structure (no searchPhrase)
        mock_dnat.search_rule.assert_called_once()
        call_args = mock_dnat.search_rule.call_args[0][0]
        assert "searchPhrase" not in call_args
        assert call_args["rowCount"] == 50  # default


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
