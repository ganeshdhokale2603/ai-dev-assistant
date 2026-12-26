import pytest

from graph.nodes.routers import route_after_gap_analysis


@pytest.mark.parametrize(
    "status,expected",
    [
        ("Implemented", "skip_code_generation"),
        ("Already Implemented", "skip_code_generation"),
        ("Partially Implemented", "generate_code"),
        ("Not Implemented", "generate_code"),
        ("Unknown", "skip_code_generation"),
    ]
)
def test_routing(status, expected):

    state = {
        "implementation_status": f"# Status\n{status}"
    }

    result = route_after_gap_analysis(state)

    assert result == expected