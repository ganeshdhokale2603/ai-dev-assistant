import re

from agents.llm import llm


# ============================================================
# Configuration
# ============================================================

VALID_STATUSES = {
    "IMPLEMENTED",
    "PARTIALLY_IMPLEMENTED",
    "NOT_IMPLEMENTED",
    "UNKNOWN",
}

MAX_SOURCE_FILES = 15
MAX_SOURCE_CHARACTERS = 12000
MAX_EVIDENCE_ITEMS = 60


# ============================================================
# Helper Functions
# ============================================================

def extract_status(text: str) -> str:
    """
    Extract implementation status from Markdown.

    This function is also used by routers.py.

    Returns:
        IMPLEMENTED
        PARTIALLY_IMPLEMENTED
        NOT_IMPLEMENTED
        UNKNOWN
    """

    if not isinstance(text, str) or not text.strip():
        return "UNKNOWN"

    match = re.search(
        r"(?im)^\s*(?:#{1,6}\s*)?Status\s*:?\s*"
        r"(?:\n\s*)?"
        r"(Already Implemented|Partially Implemented|"
        r"Not Implemented|Implemented|Unknown)\b",
        text,
    )

    if not match:
        return "UNKNOWN"

    status = (
        match.group(1)
        .strip()
        .upper()
        .replace(" ", "_")
    )

    if status == "ALREADY_IMPLEMENTED":
        return "IMPLEMENTED"

    return status if status in VALID_STATUSES else "UNKNOWN"


def normalize_validation(state):
    """
    Read structured hallucination validation.
    """

    validation = state.get(
        "hallucination_validation",
        {}
    )

    if not isinstance(validation, dict):
        validation = {}

    validation_status = str(
        validation.get("validation_status", "UNKNOWN")
    ).strip().upper()

    final_verdict = str(
        validation.get("final_verdict", "UNKNOWN")
    ).strip().upper()

    return validation, validation_status, final_verdict


def format_source_context(code_context):
    """
    Prepare limited source-code context for planning.
    """

    sections = []

    for item in (code_context or [])[:MAX_SOURCE_FILES]:

        if not isinstance(item, dict):
            continue

        file_path = item.get("file", "")
        content = item.get("content", "")

        if not isinstance(content, str):
            continue

        truncated = bool(
            item.get("truncated", False)
        )

        if len(content) > MAX_SOURCE_CHARACTERS:
            content = content[:MAX_SOURCE_CHARACTERS]
            truncated = True

        sections.append(
            f"""
FILE:
{file_path}

TRUNCATED:
{truncated}

SOURCE CODE:
{content}
"""
        )

    return "\n".join(sections)


def format_evidence(evidence_list):
    """
    Format evidence with source references.
    """

    items = []

    for item in (evidence_list or [])[:MAX_EVIDENCE_ITEMS]:

        if not isinstance(item, dict):
            continue

        file_path = item.get("file", "")
        line = item.get("line", 0)
        evidence = item.get("evidence", "")

        items.append(
            f"File: {file_path}\n"
            f"Line: {line}\n"
            f"Evidence: {evidence}"
        )

    return "\n\n".join(items) if items else "None"


def build_validation_plan(
    evidence,
    jira_comment_analysis,
    gap_analysis
):
    """
    Generate a validation-only plan.
    """

    return f"""
# Implementation Assessment

Already Implemented

# Summary

The available source-code analysis indicates
that the required functionality is implemented.

No additional development changes are currently
identified.

# Supporting Evidence

{evidence}

# Gap Analysis

{gap_analysis}

# Jira Comment Analysis

{jira_comment_analysis}

# Development Work Required

None currently identified.

# Files Requiring Changes

None currently identified.

# Recommended Action

1. Review the existing implementation evidence.
2. Execute the original Jira reproduction steps.
3. Verify the business acceptance criteria.
4. Validate behavior in SIT/UAT.
5. Perform relevant regression testing.
6. Investigate any outstanding reproduced defects.
7. Recommend closure only after successful validation.

# Final Verdict

IMPLEMENTED_AWAITING_VALIDATION
""".strip()


def build_investigation_plan(
    reason,
    gap_analysis,
    jira_comment_analysis
):
    """
    Generate a plan when implementation cannot
    be safely determined.
    """

    return f"""
# Implementation Assessment

Additional Investigation Required

# Reason

{reason}

# Gap Analysis

{gap_analysis}

# Jira Comment Analysis

{jira_comment_analysis}

# Recommended Investigation

1. Review the Jira acceptance criteria.
2. Reproduce the reported behavior.
3. Inspect relevant source-code dependencies.
4. Verify actual API responses.
5. Identify the precise failure point.
6. Confirm whether development changes are required.
7. Rerun analysis after obtaining missing evidence.

# Development Work Required

Not yet determined.

# Files Requiring Changes

Not yet determined.

# Final Verdict

INSUFFICIENT_EVIDENCE
""".strip()


def build_unsafe_plan(
    status,
    validation,
    gap_analysis
):
    """
    Prevent unsafe generated code from becoming
    an implementation recommendation.
    """

    return f"""
# Implementation Assessment

{status}

# Code Validation

FAILED

# Validation Findings

{validation}

# Gap Analysis

{gap_analysis}

# Recommended Action

1. Review invalid permissions and role references.
2. Verify referenced files and methods.
3. Correct unsupported code recommendations.
4. Run hallucination validation again.
5. Do not apply generated patches until reviewed.

# Development Work Required

Potentially required.

# Final Verdict

UNSAFE_GENERATED_CODE
""".strip()


# ============================================================
# Main LangGraph Node
# ============================================================

def create_plan(state):

    print("✅ Create Plan Node")

    # --------------------------------------------------------
    # 1. Read State
    # --------------------------------------------------------

    implementation_status = state.get(
        "implementation_status",
        ""
    )

    gap_analysis = state.get(
        "gap_analysis",
        ""
    )

    jira_comment_analysis = state.get(
        "jira_comment_analysis",
        ""
    )

    root_cause_analysis = state.get(
        "root_cause_analysis",
        ""
    )

    code_changes = state.get(
        "code_changes",
        ""
    )

    suggested_code = state.get(
        "suggested_code",
        ""
    )

    patch_suggestions = state.get(
        "patch_suggestions",
        ""
    )

    patch_validation = state.get(
        "patch_validation",
        {}
    )

    evidence_list = state.get(
        "evidence_list",
        []
    )

    discovered_permissions = state.get(
        "discovered_permissions",
        []
    )

    discovered_roles = state.get(
        "discovered_roles",
        []
    )

    hallucination_report = state.get(
        "hallucination_report",
        ""
    )

    impacted_files = state.get(
        "impacted_files",
        []
    )

    code_context = state.get(
        "code_context",
        []
    )

    # --------------------------------------------------------
    # 2. Determine Implementation Status
    # --------------------------------------------------------

    status = extract_status(
        implementation_status
    )

    gap_status = extract_status(
        gap_analysis
    )

    if status == "UNKNOWN":
        status = gap_status

    # Conflicting conclusions require investigation.
    if (
        status != "UNKNOWN"
        and gap_status != "UNKNOWN"
        and status != gap_status
    ):
        print(
            "Conflicting implementation and gap statuses"
        )

        status = "UNKNOWN"

    print(
        "Implementation Status:",
        status
    )

    # --------------------------------------------------------
    # 3. Prepare Evidence
    # --------------------------------------------------------

    evidence_context = format_evidence(
        evidence_list
    )

    source_context = format_source_context(
        code_context
    )

    # --------------------------------------------------------
    # 4. Handle Implemented Tickets
    # --------------------------------------------------------

    if status == "IMPLEMENTED":

        print(
            "Implementation confirmed. "
            "Generating validation plan."
        )

        return {
            "implementation_plan": build_validation_plan(
                evidence=evidence_context,
                jira_comment_analysis=jira_comment_analysis,
                gap_analysis=gap_analysis
            )
        }

    # --------------------------------------------------------
    # 5. Handle Unknown Status
    # --------------------------------------------------------

    if status == "UNKNOWN":

        print(
            "Implementation status requires investigation"
        )

        return {
            "implementation_plan": build_investigation_plan(
                reason=(
                    "The available evidence does not establish "
                    "implementation completeness, or the "
                    "implementation and gap assessments conflict."
                ),
                gap_analysis=gap_analysis,
                jira_comment_analysis=jira_comment_analysis
            )
        }

    # --------------------------------------------------------
    # 6. Read Hallucination Validation
    # --------------------------------------------------------

    (
        validation,
        validation_status,
        final_verdict
    ) = normalize_validation(state)

    print(
        "Hallucination Validation:",
        validation_status
    )

    print(
        "Final Validation Verdict:",
        final_verdict
    )

    # --------------------------------------------------------
    # 7. Block Confirmed Unsafe Code
    # --------------------------------------------------------

    if (
        validation_status == "FAILED"
        or final_verdict == "UNSAFE"
    ):

        print(
            "Generated code failed validation"
        )

        return {
            "implementation_plan": build_unsafe_plan(
                status=status,
                validation=validation,
                gap_analysis=gap_analysis
            )
        }

    # --------------------------------------------------------
    # 8. Handle Unverified Code
    # --------------------------------------------------------

    if (
        validation_status != "PASSED"
        or final_verdict != "SAFE"
    ):

        print(
            "Generated changes require further review"
        )

        return {
            "implementation_plan": build_investigation_plan(
                reason=(
                    "Implementation work may be required, "
                    "but the generated code or patch suggestions "
                    "have not passed all validation checks."
                ),
                gap_analysis=gap_analysis,
                jira_comment_analysis=jira_comment_analysis
            )
        }

    # --------------------------------------------------------
    # 9. Verify Source Availability
    # --------------------------------------------------------

    if not code_context or not evidence_list:

        return {
            "implementation_plan": build_investigation_plan(
                reason=(
                    "Insufficient source-code evidence "
                    "to prepare a verified implementation plan."
                ),
                gap_analysis=gap_analysis,
                jira_comment_analysis=jira_comment_analysis
            )
        }

    # --------------------------------------------------------
    # 10. Generate Implementation Plan
    # --------------------------------------------------------

    prompt = f"""
You are a Senior Angular Architect,
Technical Lead, and Code Reviewer.

Create an evidence-based implementation plan
for the Jira requirement.

==================================================
JIRA SUMMARY
==================================================

{state.get("jira_summary", "")}

==================================================
JIRA DESCRIPTION
==================================================

{state.get("jira_description", "")}

==================================================
IMPLEMENTATION STATUS
==================================================

{status}

{implementation_status}

==================================================
GAP ANALYSIS
==================================================

{gap_analysis}

==================================================
ROOT CAUSE ANALYSIS
==================================================

{root_cause_analysis}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{jira_comment_analysis}

==================================================
TICKET-SPECIFIC EVIDENCE
==================================================

{evidence_context}

==================================================
IMPACTED FILES
==================================================

{impacted_files}

==================================================
SOURCE CODE
==================================================

{source_context}

==================================================
DISCOVERED PERMISSIONS
==================================================

{discovered_permissions}

==================================================
DISCOVERED ROLES
==================================================

{discovered_roles}

==================================================
CODE CHANGE SUGGESTIONS
==================================================

{code_changes}

==================================================
SUGGESTED CODE
==================================================

{suggested_code}

==================================================
PATCH SUGGESTIONS
==================================================

{patch_suggestions}

==================================================
PATCH VALIDATION
==================================================

{patch_validation}

==================================================
HALLUCINATION VALIDATION
==================================================

{validation}

==================================================
HALLUCINATION REPORT
==================================================

{hallucination_report}

==================================================
CRITICAL RULES
==================================================

1. Use actual source-code evidence.

2. Only recommend changes for confirmed
   missing business functionality.

3. Do not invent:

   - Files
   - Methods
   - Services
   - Components
   - Permissions
   - API endpoints
   - Selectors

4. Do not recommend functionality already implemented.

5. Do not classify QA feedback, deployment status,
   or documentation as missing functionality.

6. Do not assume that a reproduced defect proves
   a missing implementation.

7. Do not assume the UI is defective when
   source data is null or empty.

8. Every proposed change must identify:

   - Existing file
   - Existing code
   - Proposed change
   - Supporting evidence
   - Reason

9. If evidence is insufficient, state:

   Additional investigation required.

10. Do not recommend filtering historical records
    merely because a field value is null.

11. Attribute-level deletion may intentionally
    set the current value to null.

12. Previous historical values may still need
    to remain available after deletion.

13. Do not recommend adding an existing field
    to a history table configuration.

14. Do not claim testing was completed unless
    actual test execution results are supplied.

15. Only recommend changes directly related
    to the Jira acceptance criteria.

16. Treat patch suggestions as proposals,
    not verified or applied changes.

==================================================
OUTPUT FORMAT
==================================================

# Implementation Assessment

# Existing Functionality

# Confirmed Missing Functionality

# Requires Verification

# Files Requiring Changes

# Exact Code Sections To Modify

For each confirmed change:

File:
Existing Code:
Proposed Change:
Supporting Evidence:
Reason:

# Step-by-Step Implementation Plan

# QA Test Scenarios

# Risks

# Final Verdict

Use only evidence-supported conclusions.
"""

    response = llm.invoke(prompt)

    plan = str(
        response.content or ""
    ).strip()

    if not plan:

        return {
            "implementation_plan": build_investigation_plan(
                reason="The implementation plan response was empty.",
                gap_analysis=gap_analysis,
                jira_comment_analysis=jira_comment_analysis
            )
        }

    print(
        "Implementation Plan Generated"
    )

    # --------------------------------------------------------
    # 11. Return LangGraph State Update
    # --------------------------------------------------------

    return {
        "implementation_plan": plan
    }