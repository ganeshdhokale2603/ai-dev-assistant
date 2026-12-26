"""
Evidence-based Jira gap analysis node for LangGraph.

Classifies requirements into:
- Confirmed implemented
- Confirmed missing
- Requires verification
- External dependencies

Prevents source-code references, Jira reports, and
unverified API assumptions from being treated as
confirmed implementation gaps.
"""

import json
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
# Evidence Classification
# ============================================================

WEAK_EVIDENCE_INDICATORS = {
    "selectedfordelete.includes",
    "personhistorydetailsection",
    "formcontrolname",
    "textcolumn(",
    "historysection.",
    "form_fields.",
    "history_table_config",
    "formfields.",
}


# ============================================================
# Helper Functions
# ============================================================

def parse_json_response(content):
    """
    Parse JSON returned by the LLM.

    Supports plain JSON and Markdown-wrapped JSON.
    """

    if not isinstance(content, str):
        return {}

    text = content.strip()

    if text.startswith("```json"):
        text = text[7:].strip()

    elif text.startswith("```"):
        text = text[3:].strip()

    if text.endswith("```"):
        text = text[:-3].strip()

    try:
        result = json.loads(text)
        return result if isinstance(result, dict) else {}

    except (json.JSONDecodeError, TypeError):
        return {}


def normalize_status(value):
    """
    Normalize implementation status.
    """

    if not isinstance(value, str):
        return "UNKNOWN"

    status = (
        value.strip()
        .upper()
        .replace(" ", "_")
    )

    if status == "ALREADY_IMPLEMENTED":
        return "IMPLEMENTED"

    return status if status in VALID_STATUSES else "UNKNOWN"


def normalize_list(value):
    """
    Normalize LLM-generated lists.
    """

    if not isinstance(value, list):
        return []

    return [
        str(item).strip()
        for item in value
        if str(item).strip()
    ]


def format_source_context(code_context):
    """
    Format loaded source files for LLM analysis.

    Preserve file paths and truncation indicators.
    """

    sections = []

    if not isinstance(code_context, list):
        return ""

    for item in code_context[:MAX_SOURCE_FILES]:

        if not isinstance(item, dict):
            continue

        content = item.get("content", "")

        if not isinstance(content, str):
            continue

        truncated = bool(item.get("truncated", False))

        if len(content) > MAX_SOURCE_CHARACTERS:
            content = content[:MAX_SOURCE_CHARACTERS]
            truncated = True

        sections.append(
            f"FILE: {item.get('file', '')}\n"
            f"TRUNCATED: {truncated}\n"
            f"SOURCE CODE:\n{content}"
        )

    return "\n\n".join(sections)


def format_evidence(evidence_list):
    """
    Format ticket-specific evidence.

    Preserve file, line, evidence, matching terms,
    evidence types, and surrounding context.
    """

    items = []

    if not isinstance(evidence_list, list):
        return "[]"

    for item in evidence_list[:MAX_EVIDENCE_ITEMS]:

        if not isinstance(item, dict):
            continue

        items.append({
            "file": item.get("file", ""),
            "line": item.get("line", 0),
            "evidence": item.get("evidence", ""),
            "matched_terms": item.get("matched_terms", []),
            "evidence_types": item.get("evidence_types", []),
            "context": item.get("context", ""),
        })

    return json.dumps(
        items,
        ensure_ascii=False,
        indent=2
    )


def extract_implementation_status(text):
    """
    Extract implementation status from Markdown.

    Example:

        # Status

        Partially Implemented
    """

    if not isinstance(text, str):
        return "UNKNOWN"

    match = re.search(
        r"(?im)^\s*#{1,6}\s*Status\s*:?\s*\n+\s*"
        r"(Already Implemented|Partially Implemented|Not Implemented|Implemented|Unknown)\b",
        text,
    )

    return(
        normalize_status(match.group(1))
        if match
        else "UNKNOWN"
    )


def format_bullets(items):
    """
    Format findings as Markdown bullets.
    """

    if not items:
        return "None"

    return "\n".join(
        f"- {item}"
        for item in items
    )


# ============================================================
# Missing Functionality Validation
# ============================================================
def classify_missing_findings(findings):
    """
    Separate missing functionality findings from
    obvious source-code references that does not
    independently demonstrate missing behavior.

    This is a conservative heuristic.

    Findings that pass this filter are not
    automatically proven missing. They must still
    be supported by direct evidence.
    """

    candidate_missing = []
    unverified_missing = []

    for finding in findings:

        if not isinstance(finding, str):
            continue

        finding = finding.strip()

        if not finding:
            continue

        normalized = finding.lower()

        weak_reference_found = any(
            indicator in normalized
            for indicator in WEAK_EVIDENCE_INDICATORS
        )

        if weak_reference_found:
            unverified_missing.append(finding)
        else:
           candidate_missing.append(finding)

    return candidate_missing, unverified_missing


# ===========================================================
# Report Generation
# ===========================================================

def build_report(
    status,
    confirmed_implemented,
    confirmed_missing,
    requires_verification,
    external_dependencies,
    outstanding_actions,
    recommended_action,
    reason,
    confidence
):
    """
    Generate the existing Markdown report format.

    Downstream LangGraph nodes remain compatible.
    """

    return f"""# Status

{status.replace('_', ' ').title()}

# Reason

{reason}

# Confirmed Implemented

{format_bullets(confirmed_implemented)}

# Confirmed Missing Functionality

{format_bullets(confirmed_missing)}

# Requires Verification

{format_bullets(requires_verification)}

# External Dependencies

{format_bullets(external_dependencies)}

# Outstanding Actions
{format_bullets(outstanding_actions)}

# Recommended Action

{recommended_action}

# Confidence Score

{confidence}"""


# ===========================================================
# Main LangGraph Node
# ===========================================================

def gap_analysis(state):
    """
    Perform evidence-based Jira gap analysis.
    Preserves the existing LangGraph output:

        {
            "gap_analysis": "Markdown report"
        }
    """

    print("Gap Analysis Node")

    # ========================================================
    # 1. Read State
    # ========================================================

    implementation_status = state.get(
        "implementation_status",
        ""
    )

    code_context = state.get(
        "code_context",
        []
    )

    evidence_list = state.get(
        "evidence_list",
        []
    )

    current_status = extract_implementation_status(
        implementation_status
    )

    #=========================================================
    # 2. Handle Missing Evidence
    # ========================================================

    if not code_context or not evidence_list:

        print(
            "Gap Analysis:Insufficient source evidence."
        )

        return {
            "gap_analysis": build_report(
                status="UNKNOWN",
                confirmed_implemented=[],
                confirmed_missing=[],
                requires_verification=[
                    "Search additional relevant source files.",
                    "Verify required business behavior.",
                ],
                external_dependencies=[],
                outstanding_actions=[
                    "Complete source-code investigation."
                ],
                recommended_action=(
                    "Additional Investigation Required"
                ),
                reason=(
                    "Insufficient source-code evidence "
                    "to identify confirmed gaps."
                ),
                confidence=0,
            )
        }

    # =======================================================
    # 3. Build LLM Prompt
    # ========================================================

    prompt = f"""
You are a Senior Angular Architect and QA Reviewer.

Evaluate Jira requirements against supplied source evidence

Your responsibility is to distinguish existing implementation,
confirmed missing functionality, reported defects, and
unverified technical assumptions.


==================================================
JI*A SUMMARY
==================================================

{state.get('jira_summary', '')}


==================================================
JIRA DESCRIPTION
==================================================

{state.get('jira_description', '')}


==================================================
IMPLEMENTATION STATUS
==================================================

{implementation_status}


==================================================
CURRENT STATUS
==================================================

{current_status}


==================================================
JIRA COMMENTS ANALYSIS
==================================================

{state.get('jira_comment_analysis', '')}


==================================================
ROOT CAUSE ANALYSIS
==================================================

{state.get('root_cause_analysis', '')}

===================================================
ROLES
==================================================

{state.get('discovered_roles',*[])}


==================================================
PERMISSIONS
===================================================

{state.get('discovered_permissions', [])}


==================================================
SOURCE CODE
==================================================

{format_source_context(code_context)}


==================================================
TICKET-SPECIFIC EVIDENCE
==================================================

{format_evidence(evidence_list)}


==================================================
EVIDENCE CLASSIFICATION RULES
==================================================

1. Classify findings as:

   - Confirmed implemented
   - Confirmed missing
   - Requires verification
   - External dependency

2. A keyword or component reference is not proof
   of working behavior.

3. A reproduced defect is not proof of missing
   implementation.

4. A backend mapping comment is not proof of
   end-to-end behavior.

5. Do not invent methods, APIs, services,
   components, or permissions.

6. Missing or truncated source and unresolved
   behavior belong under requires_verification,
   not confirmed_missing.

7. Separate QA, retest, and deployment tasks
   from missing functionality.

8. For history tickets distinguish:

   - Source data
   - Backend preservation
   - API mapping
   - Angular table configuration
   - UI rendering

9. A history column mapping does not prove
   previous values are preserved.

10. Do not propose code changes without evidence
    of a confirmed implementation gap.

11. Do not impose RBAC requirements on
    unrelated tickets.

12. Absence from a partial code search is not
    proof of absence.

13. Confirmed missing functionality requires
    direct evidence demonstrating that the
    required behavior is absent or incorrect.

14. A source-code reference showing existing
    logic cannot be used as evidence that
    functionality is missing.

15. Jira comments and QA reports establish
    reported behavior, not necessarily the
    technical root cause.

16. If an API response has not been inspected,
    do not conclude that the backend fails
    to preserve historical values.

17. If evidence supports an issue but not
    its cause, classify the finding under
    requires_verification.

18. Do not classify a field mapping, enum,
    component selector, or conditional
    expression as proof of missing functionality.

19. Do not classify a missing test result
    as confirmed missing functionality.

20. Do not infer that a method or component
    is defective merely because it appears
    in a search result.

21. Clearly distinguish:

    - Reported defect
    - Confirmed implementation gap
    - Unverified root cause

22. If evidence is insufficient or conflicting,
    return UNKNOWN.

23. Do not increase confidence merely because
    multiple files contain matching keywords.

24. Confirmed missing findings must identify
    the actual missing or incorrect behavior,
    not merely list an existing code statement.


==================================================
OUTPUT FORMAT
==================================================

Return ONLY valid JSON.

Required structure:

{{
  "status": "UNKNOWN",
  "reason": "",
  "confirmed_implemented": [],
  "confirmed_missing": [],
  "requires_verification": [],
  "external_dependencies": [],
  "outstanding_actions": [],
  "recommended_action": "",
  "confidence_score": 0
}}

Allowed status values:

IMPLEMENTED
PARTIALLY_IMPLEMENTED
NOT_IMPLEMENTED
UNKNOWN

Confidence must be an integer between 0 and 100.

Use UNKNOWN when evidence is insufficient
or conflicting.
"""

    # ========================================================
    # 4. Invoke LLM
    # ========================================================

    response = llm.invoke(prompt)

    parsed = parse_json_response(
        str(response.content)
    )

    # ========================================================
    # 5. Handle Invalid JSON
    # ========================================================

    if not parsed:

        print(
            "Gap Analysis: Invalid LLM JSON response."
        )

        return {
            "gap_analysis": build_report(
                status="UNKNOWN",
                confirmed_implemented=[],
                confirmed_missing=[],
                requires_verification=[
                    "Review the unparseable gap-analysis response."
                ],
                external_dependencies=[],
                outstanding_actions=[
                    "Verify source-code evidence."
                ],
                recommended_action=(
                    "Additional Investigation Required"
                ),
                reason=(
                    "The LLM response could not "
                    "be parsed as JSON."
                ),
                confidence=0,
            )
        }

    # ========================================================
    # 6. Normalize LLM Results
    # ========================================================

    status = normalize_status(
        parsed.get("status", "UNKNOWN")
    )

    reason = str(
        parsed.get("reason", "")
    ).strip()

    implemented = normalize_list(
        parsed.get("confirmed_implemented", [])
    )

    missing = normalize_list(
        parsed.get("confirmed_missing", [])
    )

    verification = normalize_list(
        parsed.get("requires_verification", [])
    )

    dependencies = normalize_list(
        parsed.get("external_dependencies", [])
    )

    actions = normalize_list(
        parsed.get("outstanding_actions", [])
    )

    recommendation = str(
        parsed.get("recommended_action", "")
    ).strip()

    try:
        confidence = max(
            0,
            min(
                100,
                int(
                    parsed.get("confidence_score", 0)
                )
            )
        )

    except (TypeError, ValueError):
        confidence = 0

    # ========================================================
    # 7. Validate Confirmed Missing Findings
    # ========================================================

    (
        candidate_missing,
        unverified_missing
    ) = classify_missing_findings(missing)

    missing = candidate_missing

    for finding in unverified_missing:
        verification.append(
            f"Requires evidence review: {finding}"
        )

    # ========================================================
    # 8. Validate Status Consistency
    # ========================================================

    if status == "IMPLEMENTED" and missing:

        status = "UNKNOWN"

        verification.append(
            "Assessment conflicts: implemented "
            "status with missing features."
        )

    if status == "NOT_IMPLEMENTED" and implemented:

        status = "UNKNOWN"

        verification.append(
            "Assessment conflicts: not implemented "
            "status with implemented features."
        )

    if status == "PARTIALLY_IMPLEMENTED" and not missing:

        status = "UNKNOWN"

        verification.append(
            "Partial implementation lacks a "
            "confirmed missing requirement."
        )

    # ========================================================
    # 9. Handle Unknown Status
    # ========================================================

    if status == "UNKNOWN":
        recommendation = "Additional Investigation Required"

    # ========================================================
    # 10. Remove Duplicate Findings
    # ========================================================

    implemented = list(dict.fromkeys(implemented))
    missing = list(dict.fromkeys(missing))
    verification = list(dict.fromkeys(verification))
    dependencies = list(dict.fromkeys(dependencies))
    actions = list(dict.fromkeys(actions))

    # ========================================================
    # 11. Logging
    # ========================================================

    print("Gap Analysis Status:", status)
    print("Confirmed Implemented:", len(implemented))
    print("Confirmed Missing:", len(missing))
    print("Requires Verification:", len(verification))
    print("External Dependencies:", len(dependencies))

    # ========================================================
    # 12. Return LangGraph State Update
    # ========================================================

    return {
        "gap_analysis": build_report(
            status=status,
            confirmed_implemented=implemented,
            confirmed_missing=missing,
            requires_verification=verification,
            external_dependencies=dependencies,
            outstanding_actions=actions,
            recommended_action=recommendation,
            reason=reason,
            confidence=confidence,
        )
    }