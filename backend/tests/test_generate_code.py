from unittest.mock import patch

import pytest

from graph.nodes.generate_code import generate_code


@pytest.mark.parametrize(
    "status",
    [
        "ADDITIONAL_INVESTIGATION_REQUIRED",
        "NO_CHANGES_REQUIRED",
    ]
)
def test_skips_code_generation(status):

    state = {
        "code_changes": (
            "# Code Change Suggestions\n\n"
            f"Status: {status}\n"
        ),
        "summary": "Test requirement",
        "gap_analysis": "Test gap",
        "code_context": []
    }

    with patch("graph.nodes.generate_code.llm") as mock_llm:

        result = generate_code(state)

        mock_llm.invoke.assert_not_called()

    assert "suggested_code" in result
    assert status in result["suggested_code"]


def test_unknown_suggestion_status_skips_generation():

    state = {
        "code_changes": "Unrecognized response",
        "code_context": []
    }

    with patch("graph.nodes.generate_code.llm") as mock_llm:

        result = generate_code(state)

        mock_llm.invoke.assert_not_called()

    assert "ADDITIONAL_INVESTIGATION_REQUIRED" in (
        result["suggested_code"]
    )