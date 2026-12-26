import json
from unittest.mock import patch, MagicMock

import pytest

from graph.nodes.generate_tests import (
    generate_tests,
    parse_json_response,
    format_test_cases,
)


# ============================================================
# Test Data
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
        "jira_comment_analysis": (
            "QA reported that deleted date values "
            "are not appearing in history."
        ),
        "implementation_status": "UNKNOWN",
        "gap_analysis": (
            "Requires verification of history API response."
        ),
        "root_cause_analysis": (
            "Root cause not conclusively established."
        ),
        "implementation_plan": (
            "Additional investigation required."
        ),
        "evidence_list": [
            {
                "file": "history-table-config.constants.ts",
                "line": 141,
                "evidence": (
                    "textColumn("
                    "'householdIncomeGroupUpdatedDate', "
                    "'Household Income Update Date')"
                ),
            }
        ],
        "code_context": [
            {
                "file": "history-table-config.constants.ts",
                "content": (
                    "export const historyColumns = ["
                    "textColumn("
                    "'householdIncomeGroupUpdatedDate', "
                    "'Household Income Update Date'"
                    ")];"
                ),
            }
        ],
    }


def make_llm_response(payload):
    """
    Create a mocked LLM response.
    """
    response = MagicMock()
    response.content = json.dumps(payload)
    return response


def valid_test_case(
    title="Verify previous value remains in history",
    category="REPRODUCTION",
    priority="HIGH",
):
    return {
        "title": title,
        "category": category,
        "priority": priority,
        "preconditions": [
            "A party record exists with an income update date."
        ],
        "steps": [
            "Open Marketing Information.",
            "Delete the Household Income Update Date.",
            "Open the History tab."
        ],
        "expected_result": (
            "The previous value remains available "
            "in the historical record."
        ),
        "requirement_reference": "MFS-10201",
    }


# ============================================================
# Test 1: Valid QA Test Generation
# ============================================================

def test_generate_valid_qa_tests(sample_state):

    payload = {
        "summary": "History validation scenarios",
        "test_cases": [
            valid_test_case()
        ],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

        mock_llm.invoke.assert_called_once()

    assert "test_cases" in result

    report = result["test_cases"]

    assert "Verify previous value remains in history" in report
    assert "REPRODUCTION" in report
    assert "HIGH" in report
    assert "NOT_EXECUTED" in report


# ============================================================
# Test 2: Duplicate Test Titles
# ============================================================

def test_duplicate_test_cases_removed(sample_state):

    payload = {
        "summary": "Duplicate tests",
        "test_cases": [
            valid_test_case(),
            valid_test_case(),
        ],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    report = result["test_cases"]

    assert report.count(
        "## Test Case 1:"
    ) == 1

    assert "## Test Case 2:" not in report


# ============================================================
# Test 3: Invalid JSON
# ============================================================

def test_invalid_json_handled(sample_state):

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        response = MagicMock()
        response.content = "Invalid JSON response"

        mock_llm.invoke.return_value = response

        result = generate_tests(sample_state)

    assert (
        "ADDITIONAL_INVESTIGATION_REQUIRED"
        in result["test_cases"]
    )


# ============================================================
# Test 4: Missing Steps
# ============================================================

def test_missing_steps_rejected(sample_state):

    test = valid_test_case()
    test["steps"] = []

    payload = {
        "summary": "Missing steps",
        "test_cases": [test],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    assert "## Test Case 1:" not in result["test_cases"]


# ============================================================
# Test 5: Missing Expected Result
# ============================================================

def test_missing_expected_result_rejected(sample_state):

    test = valid_test_case()
    test["expected_result"] = ""

    payload = {
        "summary": "Missing expected result",
        "test_cases": [test],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    assert "## Test Case 1:" not in result["test_cases"]


# ============================================================
# Test 6: Invalid Category
# ============================================================

def test_invalid_category_defaults_to_functional(
    sample_state
):

    payload = {
        "summary": "Invalid category",
        "test_cases": [
            valid_test_case(
                category="UNKNOWN_CATEGORY"
            )
        ],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    assert "Category: FUNCTIONAL" in result["test_cases"]


# ============================================================
# Test 7: Invalid Priority
# ============================================================

def test_invalid_priority_defaults_to_medium(
    sample_state
):

    payload = {
        "summary": "Invalid priority",
        "test_cases": [
            valid_test_case(
                priority="CRITICAL"
            )
        ],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    assert "Priority: MEDIUM" in result["test_cases"]


# ============================================================
# Test 8: Tests Are Not Marked Passed
# ============================================================

def test_generated_tests_are_not_executed(
    sample_state
):

    payload = {
        "summary": "QA scenarios",
        "test_cases": [
            valid_test_case()
        ],
        "requires_verification": [],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    report = result["test_cases"]

    assert "NOT_EXECUTED" in report
    assert "PASSED" not in report


# ============================================================
# Test 9: Empty Test Cases
# ============================================================

def test_empty_test_cases(sample_state):

    payload = {
        "summary": "No scenarios",
        "test_cases": [],
        "requires_verification": [
            "Confirm expected API behavior."
        ],
    }

    with patch(
        "graph.nodes.generate_tests.llm"
    ) as mock_llm:

        mock_llm.invoke.return_value = (
            make_llm_response(payload)
        )

        result = generate_tests(sample_state)

    assert "No test cases generated." in result["test_cases"]

    assert (
        "Confirm expected API behavior."
        in result["test_cases"]
    )


# ============================================================
# Test 10: Markdown-Wrapped JSON
# ============================================================

def test_parse_markdown_json():

    content = """```json
{
  "summary": "QA tests",
  "test_cases": []
}
```"""

    result = parse_json_response(content)

    assert result["summary"] == "QA tests"
    assert result["test_cases"] == []


# ============================================================
# Test 11: Invalid JSON Parser Input
# ============================================================

@pytest.mark.parametrize(
    "content",
    [
        "",
        "not json",
        "[]",
        None,
    ]
)
def test_parse_invalid_json(content):

    result = parse_json_response(content)

    assert result == {}


# ============================================================
# Test 12: Markdown Formatter
# ============================================================

def test_format_test_cases():

    report = format_test_cases([
        valid_test_case()
    ])

    assert "## Test Case 1:" in report
    assert "### Preconditions" in report
    assert "### Test Steps" in report
    assert "### Expected Result" in report
    assert "### Requirement Reference" in report
    assert "NOT_EXECUTED" in report