import json
import re

from agents.llm import llm


VALID_RESOLUTIONS = {
    "IMPLEMENTED",
    "PARTIALLY_IMPLEMENTED",
    "NOT_IMPLEMENTED",
    "UNKNOWN",
}

VALID_DEFECT_STATUSES = {
    "FIXED",
    "REPRODUCED",
    "AWAITING_QA",
    "IN_PROGRESS",
    "BLOCKED",
    "UNKNOWN",
}


def parse_json_response(content: str) -> dict:
    """
    Parse JSON returned by the LLM.
    Supports plain JSON and Markdown code fences.
    """

    if not content:
        return {}

    content = content.strip()

    # Remove opening JSON code fence
    if content.startswith("```json"):
        content = content[7:].strip()

    elif content.startswith("```"):
        content = content[3:].strip()

    # Remove closing code fence
    if content.endswith("```"):
        content = content[:-3].strip()

    try:
        result = json.loads(content)

        if isinstance(result, dict):
            return result

    except (json.JSONDecodeError, TypeError):
        return {}

    return {}

def ticket_resolution_checker(state):

    print("✅ Ticket Resolution Checker")

    prompt = f"""
You are a Senior Angular Technical Lead
and Software Engineering Reviewer.

Determine the implementation status and
current defect status of this Jira ticket.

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

{state.get("implementation_status", "")}

==================================================
GAP ANALYSIS
==================================================

{state.get("gap_analysis", "")}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{state.get("jira_comment_analysis", "")}

==================================================
ROOT CAUSE ANALYSIS
==================================================

{state.get("root_cause_analysis", "")}

==================================================
REVIEW REPORT
==================================================

{state.get("review_report", "")}

==================================================
SOURCE CODE EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
IMPORTANT RULES
==================================================

Evaluate two separate dimensions.

1. IMPLEMENTATION STATUS

Determine whether the required software
functionality exists.

Allowed values:

IMPLEMENTED
PARTIALLY_IMPLEMENTED
NOT_IMPLEMENTED
UNKNOWN

IMPLEMENTED:
All required functionality is supported
by source-code evidence.

PARTIALLY_IMPLEMENTED:
Some requirements are implemented,
but others are demonstrably missing.

NOT_IMPLEMENTED:
Relevant source-code evidence confirms
the required functionality is absent.

UNKNOWN:
Available evidence is insufficient
to determine implementation completeness.

Do not conclude functionality is missing
only because the reported defect is reproduced.

Do not conclude implementation is complete
only because a backend developer says
a mapping was completed.

--------------------------------------------------

2. DEFECT STATUS

Determine the current reported defect situation.

Allowed values:

FIXED
REPRODUCED
AWAITING_QA
IN_PROGRESS
BLOCKED
UNKNOWN

FIXED:
A successful verification or retest
is explicitly confirmed.

REPRODUCED:
A recent comment confirms that the
reported defect still occurs.

AWAITING_QA:
A fix is reported ready for validation,
but no subsequent test result is available.

IN_PROGRESS:
Investigation or implementation is ongoing.

BLOCKED:
A specific unresolved dependency prevents progress.

UNKNOWN:
Insufficient evidence.

Do not assume deployment or testing
was completed unless explicitly confirmed.

--------------------------------------------------

3. CONFIDENCE SCORE

Return an integer from 0 to 100.

Base confidence on:

- Source-code evidence
- Requirement coverage
- Jira comment consistency
- Root-cause evidence
- Missing information

Do not automatically return 95 or 100.

--------------------------------------------------

4. RECOMMENDED ACTION

Provide a concise actionable recommendation.

Examples:

- QA Validation
- Investigate Reproduced Defect
- Complete Remaining Development
- Implement Missing Functionality
- Additional Investigation Required

==================================================
OUTPUT FORMAT
==================================================

Return ONLY a valid JSON object.

No Markdown.
No code fences.
No additional explanations.

Required JSON structure:

{{
  "resolution_status": "UNKNOWN",
  "defect_status": "UNKNOWN",
  "confidence_score": 0,
  "recommended_action": "",
  "reason": "",
  "implementation_evidence": [],
  "missing_business_functionality": [],
  "outstanding_actions": []
}}
"""

    response = llm.invoke(prompt)

    parsed = parse_json_response(
        str(response.content)
    )

    resolution_status = str(
        parsed.get("resolution_status", "UNKNOWN")
    ).upper().strip()

    if resolution_status not in VALID_RESOLUTIONS:
        resolution_status = "UNKNOWN"

    defect_status = str(
        parsed.get("defect_status", "UNKNOWN")
    ).upper().strip()

    if defect_status not in VALID_DEFECT_STATUSES:
        defect_status = "UNKNOWN"

    try:
        confidence_score = int(
            parsed.get("confidence_score", 0)
        )
    except (ValueError, TypeError):
        confidence_score = 0

    confidence_score = max(
        0,
        min(100, confidence_score)
    )

    recommended_action = str(
        parsed.get("recommended_action", "")
    ).strip()

    reason = str(
        parsed.get("reason", "")
    ).strip()

    def ensure_list(value):
        return value if isinstance(value, list) else []

    implementation_evidence = ensure_list(
        parsed.get("implementation_evidence", [])
    )

    missing_functionality = ensure_list(
        parsed.get("missing_business_functionality", [])
    )

    outstanding_actions = ensure_list(
        parsed.get("outstanding_actions", [])
    )

    # Safe fallback if the LLM response is invalid.
    if not parsed:
        resolution_status = "UNKNOWN"
        defect_status = "UNKNOWN"
        confidence_score = 0
        recommended_action = "Additional Investigation Required"
        reason = "The resolution response could not be parsed."

    # Build a readable report for existing UI components.
    report = f"""
# Resolution

{resolution_status}

# Defect Status

{defect_status}

# Reason

{reason}

# Implementation Evidence

{implementation_evidence}

# Missing Business Functionality

{missing_functionality}

# Outstanding Actions

{outstanding_actions}

# Recommended Action

{recommended_action}

# Confidence Score

{confidence_score}
"""

    print(
        "Resolution Status:",
        resolution_status
    )

    print(
        "Defect Status:",
        defect_status
    )

    print(
        "Confidence Score:",
        confidence_score
    )

    return {
        "resolution_status": resolution_status,
        "defect_status": defect_status,
        "confidence_score": confidence_score,
        "recommended_action": recommended_action,
        "ticket_resolution": report,
    }