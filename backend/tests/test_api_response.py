"""Tests for backend/main.py response filtering and FastAPI endpoints.

Run from backend/: python -m pytest tests/test_api_response.py -v
No real Jira, Git or LLM calls are made.
"""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from main import app, build_analysis_response, RESPONSE_FIELDS


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "status": "running", "service": "AI Developer Assistant"
    }


def test_response_only_contains_allowlisted_fields():
    result = {
        "ticket": "MFS-10201",
        "jira_summary": "History issue",
        "code_context": [{"file": "private.ts", "content": "secret"}],
        "rbac_files": [{"file": "permissions.ts"}],
        "classified_files": {"ui": []},
        "internal_debug": "private",
    }
    response = build_analysis_response(result)
    assert set(response) == set(RESPONSE_FIELDS)
    for field in ("code_context", "rbac_files", "classified_files", "internal_debug"):
        assert field not in response
    assert response["ticket"] == "MFS-10201"


@pytest.mark.parametrize("value,expected", [
    (85, 85), ("95", 95), (120, 100), (-5, 0), (None, 0), ("invalid", 0)
])
def test_confidence_is_normalized(value, expected):
    response = build_analysis_response({"ticket": "MFS-1", "confidence_score": value})
    assert response["confidence_score"] == expected
    assert isinstance(response["confidence_score"], int)


def test_missing_statuses_have_safe_defaults():
    response = build_analysis_response({"ticket": "MFS-1"})
    assert response["resolution_status"] == "UNKNOWN"
    assert response["defect_status"] == "UNKNOWN"
    assert response["recommended_action"] == "Additional Investigation Required"


def test_skipped_generation_fields_are_safe():
    response = build_analysis_response({"ticket": "MFS-1", "resolution_status": "IMPLEMENTED"})
    assert response["suggested_code"] is None
    assert response["patch_suggestions"] is None
    assert response["patch_validation"] is None


def test_non_dict_workflow_result_is_rejected():
    with pytest.raises(ValueError, match="invalid result"):
        build_analysis_response(None)


def test_analyze_success_uses_mock_graph(client):
    with patch("main.graph") as mock_graph:
        mock_graph.invoke.return_value = {
            "ticket": "MFS-10201", "resolution_status": "UNKNOWN",
            "confidence_score": "75", "code_context": [{"content": "private"}],
        }
        response = client.post("/analyze?ticket=mfs-10201", json={})
        assert response.status_code == 200
        mock_graph.invoke.assert_called_once_with({"ticket": "MFS-10201"})
    body = response.json()
    assert body["confidence_score"] == 75
    assert body["resolution_status"] == "UNKNOWN"
    assert "code_context" not in body


@pytest.mark.parametrize("ticket", ["", "   "])
def test_empty_ticket_returns_400(client, ticket):
    with patch("main.graph") as mock_graph:
        response = client.post("/analyze", params={"ticket": ticket}, json={})
        assert response.status_code == 400
        mock_graph.invoke.assert_not_called()


def test_missing_ticket_parameter_returns_422(client):
    response = client.post("/analyze", json={})
    assert response.status_code == 422


def test_workflow_failure_returns_generic_500(client):
    with patch("main.graph") as mock_graph:
        mock_graph.invoke.side_effect = RuntimeError("internal secret failure")
        response = client.post("/analyze?ticket=MFS-10201", json={})
    assert response.status_code == 500
    assert response.json()["detail"] == "Ticket analysis failed. Check backend logs."
    assert "internal secret failure" not in response.text
