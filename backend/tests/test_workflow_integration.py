"""Integration tests for the conditional code-generation section of LangGraph.

This exercises real StateGraph routing and state propagation with stub nodes.
It does not invoke the full production workflow, Jira, Git, or an LLM.

Run from backend/: python -m pytest tests/test_workflow_integration.py -v
"""

from typing import TypedDict

import pytest
from langgraph.graph import END, START, StateGraph

from graph.nodes.routers import route_after_gap_analysis


class RoutingState(TypedDict, total=False):
    implementation_status: str
    gap_analysis: str
    code_changes: str
    suggested_code: str
    patch_suggestions: str
    hallucination_validation: dict
    implementation_plan: str
    visited: list[str]


def build_routing_graph():
    """Mirror production routing edges using deterministic stub nodes."""
    builder = StateGraph(RoutingState)

    def add_visit(name, updates=None):
        def node(state):
            return {"visited": state.get("visited", []) + [name], **(updates or {})}
        return node

    builder.add_node("story_point_estimator", add_visit("story_point_estimator"))
    builder.add_node("code_change_suggestions", add_visit(
        "code_change_suggestions", {"code_changes": "Status: PROPOSED"}
    ))
    builder.add_node("generate_code", add_visit(
        "generate_code", {"suggested_code": "Proposed code only"}
    ))
    builder.add_node("generate_patch", add_visit(
        "generate_patch", {"patch_suggestions": "Proposed patch only"}
    ))
    builder.add_node("hallucination_checker", add_visit(
        "hallucination_checker", {"hallucination_validation": {"validation_status": "PASSED"}}
    ))
    builder.add_node("create_plan", add_visit(
        "create_plan", {"implementation_plan": "Review or validate"}
    ))

    builder.add_edge(START, "story_point_estimator")
    builder.add_conditional_edges(
        "story_point_estimator",
        route_after_gap_analysis,
        {
            "generate_code": "code_change_suggestions",
            "skip_code_generation": "create_plan",
        },
    )
    builder.add_edge("code_change_suggestions", "generate_code")
    builder.add_edge("generate_code", "generate_patch")
    builder.add_edge("generate_patch", "hallucination_checker")
    builder.add_edge("hallucination_checker", "create_plan")
    builder.add_edge("create_plan", END)
    return builder.compile()


@pytest.fixture
def graph():
    return build_routing_graph()


@pytest.mark.parametrize("status", ["Implemented", "Already Implemented"])
def test_implemented_skips_generation(graph, status):
    result = graph.invoke({"implementation_status": f"# Status\n\n{status}"})
    assert result["visited"] == ["story_point_estimator", "create_plan"]
    assert "suggested_code" not in result
    assert "patch_suggestions" not in result
    assert "hallucination_validation" not in result
    assert result["implementation_plan"] == "Review or validate"


@pytest.mark.parametrize("status", ["Partially Implemented", "Not Implemented"])
def test_incomplete_executes_generation_and_validation(graph, status):
    result = graph.invoke({"implementation_status": f"# Status\n\n{status}"})
    assert result["visited"] == [
        "story_point_estimator",
        "code_change_suggestions",
        "generate_code",
        "generate_patch",
        "hallucination_checker",
        "create_plan",
    ]
    assert result["code_changes"] == "Status: PROPOSED"
    assert result["suggested_code"] == "Proposed code only"
    assert result["hallucination_validation"]["validation_status"] == "PASSED"


def test_unknown_skips_generation_for_investigation(graph):
    result = graph.invoke({"implementation_status": "# Status\n\nUnknown"})
    assert result["visited"] == ["story_point_estimator", "create_plan"]
    assert "suggested_code" not in result


def test_gap_status_used_when_implementation_status_unknown(graph):
    result = graph.invoke({
        "implementation_status": "# Status\n\nUnknown",
        "gap_analysis": "# Status\n\nPartially Implemented",
    })
    assert "generate_code" in result["visited"]


def test_each_route_converges_at_create_plan_once(graph):
    for status in ("Implemented", "Partially Implemented", "Unknown"):
        result = graph.invoke({"implementation_status": f"# Status\n\n{status}"})
        assert result["visited"].count("create_plan") == 1
