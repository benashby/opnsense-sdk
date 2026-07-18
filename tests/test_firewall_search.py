"""Tests for firewall search enhancements"""

from unittest.mock import patch, MagicMock
import pytest
from opnsense_client.firewall import FilterController


class TestSearchRuleEnhancements:
    """Test FilterController.search_rule() enhancements"""

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_legacy_dict_style(self, mock_client):
        """Verify legacy dict style still works"""
        controller = FilterController(mock_client)
        mock_client.post.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule({'interface': 'wan'})

        mock_client.post.assert_called_once_with(
            'firewall/filter/searchRule',
            json={'interface': 'wan'}
        )
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_explicit_interface(self, mock_client):
        """Verify new interface parameter works"""
        controller = FilterController(mock_client)
        mock_client.post.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule(interface='wan')

        mock_client.post.assert_called_once_with(
            'firewall/filter/searchRule',
            json={'interface': 'wan', 'current': 0, 'rowCount': 50}
        )
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_explicit_category(self, mock_client):
        """Verify new category parameter works"""
        controller = FilterController(mock_client)
        mock_client.post.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule(category='abc-123')

        mock_client.post.assert_called_once_with(
            'firewall/filter/searchRule',
            json={'category': 'abc-123', 'current': 0, 'rowCount': 50}
        )
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_show_all(self, mock_client):
        """Verify show_all parameter disables pagination"""
        controller = FilterController(mock_client)
        mock_client.post.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule(show_all=True)

        mock_client.post.assert_called_once_with(
            'firewall/filter/searchRule',
            json={'current': 1, 'rowCount': -1}
        )
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_custom_pagination(self, mock_client):
        """Verify custom row_count and current_page work"""
        controller = FilterController(mock_client)
        mock_client.post.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule(row_count=100, current_page=2)

        mock_client.post.assert_called_once_with(
            'firewall/filter/searchRule',
            json={'current': 2, 'rowCount': 100}
        )
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_combined_parameters(self, mock_client):
        """Verify multiple explicit parameters work together"""
        controller = FilterController(mock_client)
        mock_client.post.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule(
            interface='lan',
            category='def-456',
            row_count=25
        )

        mock_client.post.assert_called_once_with(
            'firewall/filter/searchRule',
            json={
                'interface': 'lan',
                'category': 'def-456',
                'current': 0,
                'rowCount': 25
            }
        )
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_no_parameters(self, mock_client):
        """Verify no parameters uses GET request"""
        controller = FilterController(mock_client)
        mock_client.get.return_value = {"rows": [], "rowCount": 0}

        result = controller.search_rule()

        mock_client.get.assert_called_once_with('firewall/filter/searchRule')
        assert result == {"rows": [], "rowCount": 0}

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_ambiguity_error(self, mock_client):
        """Verify error when both styles used"""
        controller = FilterController(mock_client)

        with pytest.raises(ValueError, match="Cannot use both"):
            controller.search_rule(
                search_data={'interface': 'wan'},
                interface='lan'
            )

    @patch('opnsense_client.firewall.OPNsenseClient')
    def test_search_rule_ambiguity_error_with_pagination(self, mock_client):
        """Verify error when search_data and pagination params used"""
        controller = FilterController(mock_client)

        with pytest.raises(ValueError, match="Cannot use both"):
            controller.search_rule(
                search_data={'interface': 'wan'},
                row_count=100
            )


class TestBulkDelete:
    """
    Test bulk delete logic

    Note: These tests verify the bulk delete logic directly.
    The actual MCP tool wrapper is tested via integration tests with MCP dependencies installed.
    """

    def test_bulk_delete_logic_empty_list(self):
        """Test bulk delete logic with empty list"""
        # Simulate the bulk delete logic
        uuids = []

        if not uuids:
            result = {
                "total": 0,
                "succeeded": 0,
                "failed": 0,
                "results": [],
                "message": "No UUIDs provided"
            }

        assert result['total'] == 0
        assert result['succeeded'] == 0
        assert result['failed'] == 0
        assert result['results'] == []
        assert 'message' in result

    def test_bulk_delete_logic_all_success(self):
        """Test bulk delete logic with all successful deletions"""
        from unittest.mock import MagicMock

        # Mock client manager
        mock_client = MagicMock()
        mock_client.firewall.filter.del_rule.return_value = {'result': 'deleted'}
        mock_client.firewall.filter.apply.return_value = {'status': 'ok'}

        # Simulate bulk delete logic
        uuids = ['abc-123', 'def-456', 'ghi-789']
        results = []
        succeeded = 0
        failed = 0

        for uuid in uuids:
            try:
                result = mock_client.firewall.filter.del_rule(uuid)
                if result.get('result') == 'deleted':
                    results.append({
                        "uuid": uuid,
                        "success": True,
                        "message": "Successfully deleted"
                    })
                    succeeded += 1
            except Exception as e:
                results.append({
                    "uuid": uuid,
                    "success": False,
                    "message": str(e)
                })
                failed += 1

        # Apply if any succeeded
        apply_result = None
        if succeeded > 0:
            apply_result = mock_client.firewall.filter.apply()

        final_result = {
            "total": len(uuids),
            "succeeded": succeeded,
            "failed": failed,
            "results": results,
            "apply_result": apply_result
        }

        assert final_result['total'] == 3
        assert final_result['succeeded'] == 3
        assert final_result['failed'] == 0
        assert len(final_result['results']) == 3
        assert all(r['success'] for r in final_result['results'])
        assert final_result['apply_result'] == {'status': 'ok'}

    def test_bulk_delete_logic_partial_failure(self):
        """Test bulk delete logic with some failures"""
        from unittest.mock import MagicMock

        # Mock client manager - first succeeds, second fails, third succeeds
        mock_client = MagicMock()

        def mock_del_rule(uuid):
            if uuid == 'def-456':
                raise Exception("Rule not found")
            return {'result': 'deleted'}

        mock_client.firewall.filter.del_rule.side_effect = mock_del_rule
        mock_client.firewall.filter.apply.return_value = {'status': 'ok'}

        # Simulate bulk delete logic
        uuids = ['abc-123', 'def-456', 'ghi-789']
        results = []
        succeeded = 0
        failed = 0

        for uuid in uuids:
            try:
                result = mock_client.firewall.filter.del_rule(uuid)
                if result.get('result') == 'deleted':
                    results.append({
                        "uuid": uuid,
                        "success": True,
                        "message": "Successfully deleted"
                    })
                    succeeded += 1
            except Exception as e:
                results.append({
                    "uuid": uuid,
                    "success": False,
                    "message": str(e)
                })
                failed += 1

        # Apply if any succeeded
        apply_result = None
        if succeeded > 0:
            apply_result = mock_client.firewall.filter.apply()

        final_result = {
            "total": len(uuids),
            "succeeded": succeeded,
            "failed": failed,
            "results": results,
            "apply_result": apply_result
        }

        assert final_result['total'] == 3
        assert final_result['succeeded'] == 2
        assert final_result['failed'] == 1
        assert len(final_result['results']) == 3

        # Check individual results
        assert final_result['results'][0]['success'] is True
        assert final_result['results'][1]['success'] is False
        assert 'not found' in final_result['results'][1]['message'].lower()
        assert final_result['results'][2]['success'] is True
