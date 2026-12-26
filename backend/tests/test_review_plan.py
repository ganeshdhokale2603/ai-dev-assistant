from unittest.mock import MagicMock, patch

import pytest

from graph.nodes.review_plan import review_plan


# ============================================================
# Test Fixtures
# ============================================================

@pytest.fixture
def sample_state():
    return {
        "ticket": "MFS-10201",

        "jira_summary": (
            "Check History Deletes - "
            "Household Income Update Date Fields"
        ),

        "jira_description": (
            "Previous values should remain visible "
            "in history after attribute-level deletion."
        ),

        "implementation_status": (
            "# Status\n\nPartially Implemented"
        ),

        "gap_analysis": (
            "# Status\n\nPartially Implemented"
        ),

        "root_cause_analysis": (
            "History behavior requires verification."
        ),

        "jira_comment_analysis": (
            "QA reported that previous values "
            "are not displayed in history."
        ),

        "discovered_permissions": [
            "fullAccess",
            "contactAdd",
            "contactUpdate",
            "contactDelete",
        ],

        "discovered_roles": [
            "Admin",
            "FullUpdate",
            "PartialUpdate",
            "ReadOnly",
        ],

        "impacted_files": [
            {
                "file": "history-details.component.ts",
                "score": 500,
            }
        ],

        "code_context": [
            {
                "file": "history-details.component.ts",
                "content": (
                    "export class HistoryDetailsComponent {\n"
                    "  loadHistory() {}\n"
                    "}\n"
                ),
            }
        ],

        "evidence_list": [
            {
                "file": "history-details.component.ts",
                "line": 2,
                "evidence": "loadHistory() {}",
            }
        ],

        "code_changes": (
            "# Code Change Suggestions\n\n"
            "Status: PROPOSED"
        ),

        "suggested_code": (
            "this.permissionService.can('fullAccess')"
        ),

        "patch_suggestions": (
            "# Patch Suggestions\n\n"
            "PROPOSED"
        ),

        "implementation_plan": (
            "# Implementation Plan\n\n"
            "Verify history behavior."
        ),

        "test_cases": (
            "# QA Test Cases\n\n"
            "Verify previous values remain in history.\n\n"
            "NOT_EXECUTED"
        ),

        "hallucination_report": (
            "# Final Verdict\n\nSAFE"
        ),

        "hallucination_validation": {
            "validation_status": "PASSED",
            "final_verdict": "SAFE",
            "invalid_permissions": [],
            "roles_used_as_permissions": [],
        },

        "patch_validation": {
            "status": "PASSED",
            "safe_to_apply": False,
        },
    }


def mock_llm_response(content):
    response = MagicMock()
    response.content = content
    return response


def run_review(state, llm_content):
    """
    Execute review_plan with a mocked LLM.
    """

    with patch(
        "graph.nodes.review_plan.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            mock_llm_response(llm_content)
        )

        result = review_plan(state)

        return result, mock_llm


# ============================================================
# Test 1: Invalid Permission
# ============================================================

def test_invalid_permission_rejected(sample_state):

    sample_state["suggested_code"] = (
        "this.permissionService.can('edit')"
    )

    result, mock_llm = run_review(
        sample_state,
        ""
    )

    assert "NOT_SUPPORTED" in result["review_report"]

    assert "edit" in result["review_report"]

    mock_llm.invoke.assert_not_called()


# ============================================================
# Test 2: Role Used As Permission
# ============================================================

def test_role_used_as_permission_rejected(sample_state):

    sample_state["suggested_code"] = (
        "this.permissionService.can('ReadOnly')"
    )

    result, mock_llm = run_review(
        sample_state,
        ""
    )

    assert "NOT_SUPPORTED" in result["review_report"]

    assert "ReadOnly" in result["review_report"]

    mock_llm.invoke.assert_not_called()


# ============================================================
# Test 3: Failed Hallucination Validation
# ============================================================

def test_failed_hallucination_validation(sample_state):

    sample_state["hallucination_validation"] = {
        "validation_status": "FAILED",
        "final_verdict": "UNSAFE",
    }

    result, mock_llm = run_review(
        sample_state,
        ""
    )

    assert "NOT_SUPPORTED" in result["review_report"]

    mock_llm.invoke.assert_not_called()


# ============================================================
# Test 4: Unsafe LLM Verdict
# ============================================================

def test_unsafe_final_verdict(sample_state):

    sample_state["hallucination_validation"] = {
        "validation_status": "PASSED",
        "final_verdict": "UNSAFE",
    }

    result, mock_llm = run_review(
        sample_state,
        ""
    )

    assert "NOT_SUPPORTED" in result["review_report"]

    mock_llm.invoke.assert_not_called()


# ============================================================
# Test 5: Unverified Patch Cannot Be Supported
# ============================================================

def test_unverified_patch_downgrades_supported(
    sample_state
):

    sample_state["patch_validation"] = {
        "status": "REQUIRES_REVIEW",
        "safe_to_apply": False,
    }

    llm_content = """
# Valid Findings

History component exists.

# Final Verdict

SUPPORTED

# Justification

Source code was reviewed.
"""

    result, mock_llm = run_review(
        sample_state,
        llm_content
    )

    assert "PARTIALLY_SUPPORTED" in (
        result["review_report"]
    )

    mock_llm.invoke.assert_called_once()


# ============================================================
# Test 6: Partially Safe Hallucination Result
# ============================================================

def test_partially_safe_downgrades_supported(
    sample_state
):

    sample_state["hallucination_validation"] = {
        "validation_status": "PASSED",
        "final_verdict": "PARTIALLY_SAFE",
    }

    llm_content = """
# Final Verdict

SUPPORTED
"""

    result, mock_llm = run_review(
        sample_state,
        llm_content
    )

    assert "PARTIALLY_SUPPORTED" in (
        result["review_report"]
    )

    mock_llm.invoke.assert_called_once()


# ============================================================
# Test 7: Safe Review
# ============================================================

def test_valid_review_can_be_supported(sample_state):

    llm_content = """
# Valid Findings

The referenced permission exists.

# Final Verdict

SUPPORTED

# Justification

The supplied evidence supports the findings.
"""

    result, mock_llm = run_review(
        sample_state,
        llm_content
    )

    assert "SUPPORTED" in result["review_report"]

    assert "PARTIALLY_SUPPORTED" not in (
        result["review_report"]
    )

    mock_llm.invoke.assert_called_once()


# ============================================================
# Test 8: Empty LLM Response
# ============================================================

def test_empty_llm_response(sample_state):

    result, mock_llm = run_review(
        sample_state,
        ""
    )

    assert "NOT_SUPPORTED" in result["review_report"]

    mock_llm.invoke.assert_called_once()


# ============================================================
# Test 9: Missing Final Verdict
# ============================================================

def test_missing_final_verdict(sample_state):

    llm_content = """
# Valid Findings

Some evidence was found.
"""

    result, mock_llm = run_review(
        sample_state,
        llm_content
    )

    assert "# Final Verdict" in result["review_report"]

    assert "NOT_SUPPORTED" in result["review_report"]

    mock_llm.invoke.assert_called_once()


# ============================================================
# Test 10: Invalid Permission in Patch
# ============================================================

def test_invalid_permission_in_patch(sample_state):

    sample_state["suggested_code"] = ""

    sample_state["patch_suggestions"] = (
        "this.permissionService.can('delete')"
    )

    result, mock_llm = run_review(
        sample_state,
        ""
    )

    assert "NOT_SUPPORTED" in result["review_report"]

    assert "delete" in result["review_report"]

    mock_llm.invoke.assert_not_called()