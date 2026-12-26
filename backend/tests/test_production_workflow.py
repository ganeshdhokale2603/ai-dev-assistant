from unittest.mock import MagicMock

import pytest

from langgraph.graph import StateGraph, END

from graph.state import AgentState
from graph.nodes.routers import route_after_gap_analysis


# ============================================================
# Test Configuration
# ============================================================

IMPLEMENTED = "IMPLEMENTED"
PARTIAL = "PARTIALLY_IMPLEMENTED"
UNKNOWN = "UNKNOWN"


# ============================================================
# Mock Node Factory
# ============================================================

def mock_node(name, updates=None):
    """
    Create a mock LangGraph node.

    Records execution order without calling
    Jira, Git, or OpenAI.
    """

    def node(state):

        execution_log = state.get(
            "execution_log",
            []
        )

        execution_log = execution_log + [name]

        result = {
            "execution_log": execution_log
        }

        if updates:
            result.update(updates)

        return result

    return node


# ============================================================
# Build Test Workflow
# ============================================================

def build_test_workflow(status):

    builder = StateGraph(AgentState)

    # --------------------------------------------
    # Jira
    # --------------------------------------------

    builder.add_node(
        "fetch_jira",
        mock_node(
            "fetch_jira",
            {
                "jira_summary": "Test Jira Ticket",
                "jira_description": "Test description",
            }
        )
    )

    builder.add_node(
        "jira_comments_analyzer",
        mock_node(
            "jira_comments_analyzer",
            {
                "jira_comment_analysis": "Test comments"
            }
        )
    )

    builder.add_node(
        "analyze_ticket",
        mock_node(
            "analyze_ticket",
            {
                "summary": "Test requirement"
            }
        )
    )

    # --------------------------------------------
    # Code Search
    # --------------------------------------------

    builder.add_node(
        "extract_keywords",
        mock_node(
            "extract_keywords",
            {
                "keywords": '["test"]'
            }
        )
    )

    builder.add_node(
        "search_code",
        mock_node(
            "search_code",
            {
                "impacted_files": []
            }
        )
    )

    builder.add_node(
        "classify_files",
        mock_node(
            "classify_files",
            {
                "classified_files": {}
            }
        )
    )

    builder.add_node(
        "read_source",
        mock_node(
            "read_source",
            {
                "code_context": []
            }
        )
    )

    # --------------------------------------------
    # Evidence and Implementation
    # --------------------------------------------

    builder.add_node(
        "evidence_extractor",
        mock_node(
            "evidence_extractor",
            {
                "evidence_list": []
            }
        )
    )

    builder.add_node(
        "implementation_status",
        mock_node(
            "implementation_status",
            {
                "implementation_status": (
                    f"# Status\n\n{status.replace('_', ' ').title()}"
                )
            }
        )
    )

    builder.add_node(
        "gap_analysis",
        mock_node(
            "gap_analysis",
            {
                "gap_analysis": (
                    f"# Status\n\n{status.replace('_', ' ').title()}"
                )
            }
        )
    )

    # --------------------------------------------
    # Code Generation
    # --------------------------------------------

    builder.add_node(
        "code_change_suggestions",
        mock_node(
            "code_change_suggestions",
            {
                "code_changes": "Status: PROPOSED"
            }
        )
    )

    builder.add_node(
        "generate_code",
        mock_node(
            "generate_code",
            {
                "suggested_code": "Proposed code"
            }
        )
    )

    builder.add_node(
        "generate_patch",
        mock_node(
            "generate_patch",
            {
                "patch_suggestions": "Proposed patch"
            }
        )
    )

    builder.add_node(
        "hallucination_checker",
        mock_node(
            "hallucination_checker",
            {
                "hallucination_validation": {
                    "validation_status": "PASSED",
                    "final_verdict": "SAFE",
                }
            }
        )
    )

    # --------------------------------------------
    # Plan and Review
    # --------------------------------------------

    builder.add_node(
        "create_plan",
        mock_node(
            "create_plan",
            {
                "implementation_plan": "Test plan"
            }
        )
    )

    builder.add_node(
        "generate_tests",
        mock_node(
            "generate_tests",
            {
                "test_cases": "NOT_EXECUTED"
            }
        )
    )

    builder.add_node(
        "review_plan",
        mock_node(
            "review_plan",
            {
                "review_report": "SUPPORTED"
            }
        )
    )

    # --------------------------------------------
    # Resolution
    # --------------------------------------------

    builder.add_node(
        "ticket_resolution_checker",
        mock_node(
            "ticket_resolution_checker",
            {
                "resolution_status": status,
                "defect_status": "UNKNOWN",
                "confidence_score": 80,
                "recommended_action": "QA Validation",
            }
        )
    )

    # --------------------------------------------
    # PR and QA
    # --------------------------------------------

    builder.add_node(
        "generate_pr",
        mock_node(
            "generate_pr",
            {
                "pr_description": "Test PR"
            }
        )
    )

    builder.add_node(
        "generate_qa_summary",
        mock_node(
            "generate_qa_summary",
            {
                "qa_summary": "Test QA Summary"
            }
        )
    )

    # --------------------------------------------
    # Workflow Edges
    # --------------------------------------------

    builder.set_entry_point("fetch_jira")

    edges = [
        ("fetch_jira", "jira_comments_analyzer"),
        ("jira_comments_analyzer", "analyze_ticket"),
        ("analyze_ticket", "extract_keywords"),
        ("extract_keywords", "search_code"),
        ("search_code", "classify_files"),
        ("classify_files", "read_source"),
        ("read_source", "evidence_extractor"),
        ("evidence_extractor", "implementation_status"),
        ("implementation_status", "gap_analysis"),
    ]

    for source, target in edges:
        builder.add_edge(source, target)

    # --------------------------------------------
    # Conditional Routing
    # --------------------------------------------

    builder.add_conditional_edges(
        "gap_analysis",
        route_after_gap_analysis,
        {
            "generate_code": "code_change_suggestions",
            "skip_code_generation": "create_plan",
        }
    )

    builder.add_edge(
        "code_change_suggestions",
        "generate_code"
    )

    builder.add_edge(
        "generate_code",
        "generate_patch"
    )

    builder.add_edge(
        "generate_patch",
        "hallucination_checker"
    )

    builder.add_edge(
        "hallucination_checker",
        "create_plan"
    )

    # --------------------------------------------
    # Final Workflow
    # --------------------------------------------

    builder.add_edge("create_plan", "generate_tests")
    builder.add_edge("generate_tests", "review_plan")
    builder.add_edge("review_plan", "ticket_resolution_checker")
    builder.add_edge("ticket_resolution_checker", "generate_pr")
    builder.add_edge("generate_pr", "generate_qa_summary")
    builder.add_edge("generate_qa_summary", END)

    return builder.compile()


# ============================================================
# Tests
# ============================================================

def test_implemented_ticket_skips_code_generation():

    graph = build_test_workflow(IMPLEMENTED)

    result = graph.invoke({
        "ticket": "MFS-10102"
    })

    assert result["resolution_status"] == IMPLEMENTED

    assert "suggested_code" not in result

    assert "patch_suggestions" not in result

    assert result["test_cases"] == "NOT_EXECUTED"


def test_partial_ticket_generates_code():

    graph = build_test_workflow(PARTIAL)

    result = graph.invoke({
        "ticket": "MFS-10201"
    })

    assert result["resolution_status"] == PARTIAL

    assert result["suggested_code"] == "Proposed code"

    assert result["patch_suggestions"] == "Proposed patch"

    assert result["hallucination_validation"]["validation_status"] == "PASSED"


def test_unknown_ticket_skips_code_generation():

    graph = build_test_workflow(UNKNOWN)

    result = graph.invoke({
        "ticket": "MFS-10201"
    })

    assert result["resolution_status"] == UNKNOWN

    assert "suggested_code" not in result

    assert "patch_suggestions" not in result


def test_workflow_returns_required_fields():

    graph = build_test_workflow(PARTIAL)

    result = graph.invoke({
        "ticket": "MFS-10201"
    })

    required_fields = [
        "ticket",
        "jira_summary",
        "implementation_status",
        "gap_analysis",
        "resolution_status",
        "defect_status",
        "confidence_score",
        "recommended_action",
        "test_cases",
        "review_report",
        "pr_description",
        "qa_summary",
    ]

    for field in required_fields:
        assert field in result


def test_unsafe_code_requires_validation():

    graph = build_test_workflow(PARTIAL)

    result = graph.invoke({
        "ticket": "MFS-10201"
    })

    assert result["hallucination_validation"]["validation_status"] == "PASSED"

    assert result["review_report"] == "SUPPORTED"