from typing import TypedDict, List, Dict, Any


class AgentState(TypedDict, total=False):

    # ==========================================
    # Ticket Information
    # ==========================================

    ticket: str

    jira_summary: str
    jira_description: str

    jira_assignee: dict
    jira_reporter: dict
    jira_labels: list
    jira_comments: list

    jira_comment_analysis: str

    # ==========================================
    # Ticket Analysis
    # ==========================================

    summary: str
    keywords: str

    # ==========================================
    # Source Code Search
    # ==========================================

    impacted_files: List[Dict[str, Any]]
    code_context: List[Dict[str, Any]]

    classified_files: dict

    # ==========================================
    # RBAC Analysis
    # ==========================================

    rbac_files: list

    discovered_roles: list
    discovered_permissions: list[str]

    # ==========================================
    # Evidence Extraction
    # ==========================================

    evidence_list: list
    readonly_evidence: list

    # ==========================================
    # Implementation Analysis
    # ==========================================

    implementation_status: str
    gap_analysis: str

    code_changes: str
    suggested_code: str

    hallucination_report: str

    implementation_plan: str
    test_cases: str
    review_report: str

    # ==========================================
    # Git Analysis
    # ==========================================

    git_branch: str

    modified_files: list
    changed_files: list
    recent_commits: list

    git_diff_analysis: str

    # ==========================================
    # Dependency and Impact Analysis
    # ==========================================

    dependency_analysis: str
    impact_analysis: str

    codebase_knowledge: str

    # ==========================================
    # Root Cause and Similar Tickets
    # ==========================================

    root_cause_analysis: str
    similar_tickets: str

    # ==========================================
    # Ticket Resolution
    # ==========================================

    ticket_resolution: str

    confidence_score: int
    recommended_action: str

    # ==========================================
    # Patch Generation
    # ==========================================

    patch_validation: dict
    patch_suggestions: str

    # ==========================================
    # Story Point Estimation
    # ==========================================

    story_point_estimate: str

    # ==========================================
    # PR Generation
    # ==========================================

    pr_title: str
    pr_description: str

    # ==========================================
    # Communication
    # ==========================================

    ado_comment: str
    work_item_comment: str

    # ==========================================
    # QA and Regression
    # ==========================================

    qa_summary: str
    regression_summary: str

    hallucination_validation: dict

    resolution_status: str
    defect_status: str
    