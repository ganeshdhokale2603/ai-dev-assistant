from langgraph.graph import StateGraph

from graph.state import AgentState

# ==================================================
# Node Imports
# ==================================================

from graph.nodes.fetch_jira import fetch_jira

from graph.nodes.analyze_ticket import analyze_ticket

from graph.nodes.extract_keywords import extract_keywords

from graph.nodes.search_code import search_project

from graph.nodes.read_source import read_source_code

from graph.nodes.git_analysis import git_analysis

from graph.nodes.create_plan import create_plan

from graph.nodes.generate_tests import generate_tests

from graph.nodes.gap_analysis import gap_analysis

from graph.nodes.code_change_suggestions import (
    code_change_suggestions
)

from graph.nodes.generate_code import generate_code

from graph.nodes.implementation_status import (
    implementation_status
)

from graph.nodes.review_plan import review_plan

from graph.nodes.extract_permissions import (
    extract_permissions
)

from graph.nodes.load_rbac_files import (
    load_rbac_files
)

from graph.nodes.classify_files import classify_files

from graph.nodes.hallucination_checker import (
    hallucination_checker
)

from graph.nodes.evidence_extractor import (
    evidence_extractor
)

from graph.nodes.ticket_resolution_checker import (
    ticket_resolution_checker
)

from graph.nodes.generate_pr import generate_pr

from graph.nodes.ado_comment_generator import (
    ado_comment_generator
)

from graph.nodes.generate_work_item_comment import (
    generate_work_item_comment
)

from graph.nodes.generate_qa_summary import (
    generate_qa_summary
)

from graph.nodes.regression_analyzer import (
    regression_analyzer
)

from graph.nodes.jira_comments_analyzer import (
    jira_comments_analyzer
)

from graph.nodes.generate_patch import generate_patch

from graph.nodes.dependency_analysis import (
    dependency_analysis
)

from graph.nodes.impact_analyzer import impact_analyzer

from graph.nodes.story_point_estimator import (
    story_point_estimator
)

from graph.nodes.git_diff_analyzer import (
    git_diff_analyzer
)

from graph.nodes.codebase_qa import codebase_qa

from graph.nodes.similar_ticket_finder import (
    similar_ticket_finder
)

from graph.nodes.root_cause_analyzer import (
    root_cause_analyzer
)

# ==================================================
# Router
# ==================================================

from graph.nodes.routers import route_after_gap_analysis

# ==================================================
# Performance Monitoring
# ==================================================

from graph.utils.node_timer import timed_node


# ==================================================
# Initialize LangGraph
# ==================================================

builder = StateGraph(AgentState)


# ==================================================
# Timed Node Registration Helper
# ==================================================

def add_timed_node(name, function):
    """
    Register a LangGraph node with execution timing.

    Each node:
    - Receives the original state.
    - Executes its original function.
    - Logs execution duration.
    - Returns the original result.
    - Propagates exceptions.
    """

    builder.add_node(
        name,
        timed_node(name, function)
    )


# ==================================================
# Register All Nodes With Timing
# ==================================================

add_timed_node(
    "fetch_jira",
    fetch_jira
)

add_timed_node(
    "jira_comments_analyzer",
    jira_comments_analyzer
)

add_timed_node(
    "similar_ticket_finder",
    similar_ticket_finder
)

add_timed_node(
    "analyze_ticket",
    analyze_ticket
)

add_timed_node(
    "extract_keywords",
    extract_keywords
)

add_timed_node(
    "search_code",
    search_project
)

add_timed_node(
    "classify_files",
    classify_files
)

add_timed_node(
    "read_source",
    read_source_code
)

add_timed_node(
    "load_rbac_files",
    load_rbac_files
)

add_timed_node(
    "extract_permissions",
    extract_permissions
)

add_timed_node(
    "evidence_extractor",
    evidence_extractor
)

add_timed_node(
    "dependency_analysis",
    dependency_analysis
)

add_timed_node(
    "codebase_qa",
    codebase_qa
)

add_timed_node(
    "implementation_status",
    implementation_status
)

add_timed_node(
    "root_cause_analyzer",
    root_cause_analyzer
)

add_timed_node(
    "git_analysis",
    git_analysis
)

add_timed_node(
    "git_diff_analyzer",
    git_diff_analyzer
)

add_timed_node(
    "impact_analyzer",
    impact_analyzer
)

add_timed_node(
    "gap_analysis",
    gap_analysis
)

add_timed_node(
    "story_point_estimator",
    story_point_estimator
)

add_timed_node(
    "code_change_suggestions",
    code_change_suggestions
)

add_timed_node(
    "generate_code",
    generate_code
)

add_timed_node(
    "generate_patch",
    generate_patch
)

add_timed_node(
    "hallucination_checker",
    hallucination_checker
)

add_timed_node(
    "create_plan",
    create_plan
)

add_timed_node(
    "generate_tests",
    generate_tests
)

add_timed_node(
    "review_plan",
    review_plan
)

add_timed_node(
    "ticket_resolution_checker",
    ticket_resolution_checker
)

add_timed_node(
    "generate_pr",
    generate_pr
)

add_timed_node(
    "regression_analyzer",
    regression_analyzer
)

add_timed_node(
    "ado_comment_generator",
    ado_comment_generator
)

add_timed_node(
    "generate_work_item_comment",
    generate_work_item_comment
)

add_timed_node(
    "generate_qa_summary",
    generate_qa_summary
)


# ==================================================
# Entry Point
# ==================================================

builder.set_entry_point(
    "fetch_jira"
)


# ==================================================
# Phase 1: Jira Analysis
# ==================================================

builder.add_edge(
    "fetch_jira",
    "jira_comments_analyzer"
)

builder.add_edge(
    "jira_comments_analyzer",
    "similar_ticket_finder"
)

builder.add_edge(
    "similar_ticket_finder",
    "analyze_ticket"
)

builder.add_edge(
    "analyze_ticket",
    "extract_keywords"
)


# ==================================================
# Phase 2: Source Code Discovery
# ==================================================

builder.add_edge(
    "extract_keywords",
    "search_code"
)

builder.add_edge(
    "search_code",
    "classify_files"
)

builder.add_edge(
    "classify_files",
    "read_source"
)


# ==================================================
# Phase 3: RBAC and Evidence Extraction
# ==================================================

builder.add_edge(
    "read_source",
    "load_rbac_files"
)

builder.add_edge(
    "load_rbac_files",
    "extract_permissions"
)

builder.add_edge(
    "extract_permissions",
    "evidence_extractor"
)


# ==================================================
# Phase 4: Technical Analysis
# ==================================================

builder.add_edge(
    "evidence_extractor",
    "dependency_analysis"
)

builder.add_edge(
    "dependency_analysis",
    "codebase_qa"
)

builder.add_edge(
    "codebase_qa",
    "implementation_status"
)

builder.add_edge(
    "implementation_status",
    "root_cause_analyzer"
)


# ==================================================
# Phase 5: Git Analysis
# ==================================================

builder.add_edge(
    "root_cause_analyzer",
    "git_analysis"
)

builder.add_edge(
    "git_analysis",
    "git_diff_analyzer"
)

builder.add_edge(
    "git_diff_analyzer",
    "impact_analyzer"
)


# ==================================================
# Phase 6: Gap Analysis and Estimation
# ==================================================

builder.add_edge(
    "impact_analyzer",
    "gap_analysis"
)

builder.add_edge(
    "gap_analysis",
    "story_point_estimator"
)


# ==================================================
# Phase 7: Conditional Code Generation
# ==================================================

builder.add_conditional_edges(
    "story_point_estimator",
    route_after_gap_analysis,
    {
        "generate_code": "code_change_suggestions",
        "skip_code_generation": "create_plan"
    }
)


# ==================================================
# Phase 8: Code Generation and Validation
# ==================================================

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


# ==================================================
# Phase 9: Implementation Planning
# ==================================================

builder.add_edge(
    "create_plan",
    "generate_tests"
)

builder.add_edge(
    "generate_tests",
    "review_plan"
)


# ==================================================
# Phase 10: Ticket Resolution
# ==================================================

builder.add_edge(
    "review_plan",
    "ticket_resolution_checker"
)


# ==================================================
# Phase 11: PR Generation
# ==================================================

builder.add_edge(
    "ticket_resolution_checker",
    "generate_pr"
)


# ==================================================
# Phase 12: Regression Analysis
# ==================================================

builder.add_edge(
    "generate_pr",
    "regression_analyzer"
)


# ==================================================
# Phase 13: Communication Generation
# ==================================================

builder.add_edge(
    "regression_analyzer",
    "ado_comment_generator"
)

builder.add_edge(
    "ado_comment_generator",
    "generate_work_item_comment"
)

builder.add_edge(
    "generate_work_item_comment",
    "generate_qa_summary"
)


# ==================================================
# Finish Point
# ==================================================

builder.set_finish_point(
    "generate_qa_summary"
)


# ==================================================
# Compile Graph
# ==================================================

graph = builder.compile()