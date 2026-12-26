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
        parsed = json.loads(text)

        if isinstance(parsed, dict):
            return parsed

    except (json.JSONDecodeError, TypeError):
        pass

    return {}


def normalize_status(value):
    """
    Normalize implementation status.
    """

    if not isinstance(value, str):
        return "UNKNOWN"

    status = value.strip().upper().replace(
        " ",
        "_"
    )

    if status == "ALREADY_IMPLEMENTED":
        return "IMPLEMENTED"

    if status in VALID_STATUSES:
        return status

    return "UNKNOWN"


def normalize_list(value):
    """
    Ensure the LLM returns lists for expected fields.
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
    Prepare source-code context for the LLM.

    Preserve file names and truncation indicators.
    """

    sections = []

    for item in code_context[:MAX_SOURCE_FILES]:

        if not isinstance(item, dict):
            continue

        file_name = item.get(
            "file",
            ""
        )

        content = item.get(
            "content",
            ""
        )

        if not isinstance(content, str):
            continue

        truncated = item.get(
            "truncated",
            False
        )

        if len(content) > MAX_SOURCE_CHARACTERS:
            content = content[:MAX_SOURCE_CHARACTERS]
            truncated = True

        sections.append(
            f"""
FILE:
{file_name}

TRUNCATED:
{truncated}

SOURCE CODE:
{content}
"""
        )

    return "\n".join(sections)


def format_evidence(evidence_list):
    """
    Prepare evidence with source file,
    line number, matched terms, and context.
    """

    formatted = []

    for item in evidence_list[:MAX_EVIDENCE_ITEMS]:

        if not isinstance(item, dict):
            continue

        formatted.append({
            "file": item.get("file", ""),
            "line": item.get("line", 0),
            "evidence": item.get("evidence", ""),
            "matched_terms": item.get(
                "matched_terms",
                []
            ),
            "evidence_types": item.get(
                "evidence_types",
                []
            ),
            "context": item.get("context", ""),
        })

    return json.dumps(
        formatted,
        ensure_ascii=False,
        indent=2
    )


def build_report(
    status,
    reason,
    implemented_features,
    missing_features,
    requires_verification,
    evidence,
    confidence
):
    """
    Build Markdown output compatible with
    existing downstream LangGraph nodes.
    """

    def bullet_list(items):

        if not items:
            return "None"

        return "\n".join(
            f"- {item}"
            for item in items
        )

    return f"""
# Status

{status.replace("_", " ").title()}

# Reason

{reason}

# Implemented Features

{bullet_list(implemented_features)}

# Missing Features

{bullet_list(missing_features)}

# Requires Verification

{bullet_list(requires_verification)}

# Evidence

{bullet_list(evidence)}

# Confidence Score

{confidence}
""".strip()


# ============================================================
# Main LangGraph Node
# ============================================================

def implementation_status(state):

    print("✅ Implementation Status Node")

    # --------------------------------------------------------
    # 1. Read State
    # --------------------------------------------------------

    jira_summary = state.get(
        "jira_summary",
        ""
    )

    jira_description = state.get(
        "jira_description",
        ""
    )

    requirement_summary = state.get(
        "summary",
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

    discovered_permissions = state.get(
        "discovered_permissions",
        []
    )

    discovered_roles = state.get(
        "discovered_roles",
        []
    )

    jira_comment_analysis = state.get(
        "jira_comment_analysis",
        ""
    )

    # --------------------------------------------------------
    # 2. Handle Missing Source Evidence
    # --------------------------------------------------------

    if not code_context or not evidence_list:

        print(
            "Implementation Status: Insufficient evidence"
        )

        report = build_report(
            status="UNKNOWN",
            reason=(
                "Insufficient source-code evidence "
                "to determine implementation completeness."
            ),
            implemented_features=[],
            missing_features=[],
            requires_verification=[
                "Search additional relevant source files.",
                "Verify the required business behavior."
            ],
            evidence=[],
            confidence=0
        )

        return {
            "implementation_status": report
        }

    # --------------------------------------------------------
    # 3. Prepare Evidence
    # --------------------------------------------------------

    source_code = format_source_context(
        code_context
    )

    evidence_context = format_evidence(
        evidence_list
    )

    # --------------------------------------------------------
    # 4. Build LLM Prompt
    # --------------------------------------------------------

    prompt = f"""
You are a Senior Angular Architect,
Technical Lead, and Code Reviewer.

Determine whether the Jira requirement
is implemented in the supplied source code.

==================================================
JIRA SUMMARY
==================================================

{jira_summary}

==================================================
JIRA DESCRIPTION
==================================================

{jira_description}

==================================================
REQUIREMENT ANALYSIS
==================================================

{requirement_summary}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{jira_comment_analysis}

==================================================
DISCOVERED ROLES
==================================================

{discovered_roles}

==================================================
DISCOVERED PERMISSIONS
==================================================

{discovered_permissions}

==================================================
SOURCE CODE
==================================================

{source_code}

==================================================
TICKET-SPECIFIC EVIDENCE
==================================================

{evidence_context}

==================================================
PURPOSE
==================================================

Evaluate actual requirement coverage.

Distinguish:

1. CONFIRMED IMPLEMENTED

Source code demonstrates the required behavior.

2. PARTIALLY IMPLEMENTED

Some requirements are implemented,
but other required functionality is demonstrably missing.

3. NOT IMPLEMENTED

The available relevant source code establishes
that the required functionality is absent.

4. UNKNOWN

Evidence is insufficient or conflicting.

==================================================
CRITICAL EVALUATION RULES
==================================================

1. Evaluate each business requirement separately.

2. Use source-code evidence before making conclusions.

3. A keyword match is not proof of implementation.

4. A component existing is not proof that
   its business behavior works correctly.

5. A field appearing in a table configuration
   proves the mapping exists, not that the
   historical value is correctly retrieved.

6. A reproduced defect does not automatically
   prove missing implementation.

7. Backend mapping confirmation does not
   automatically prove end-to-end behavior.

8. Do not classify functionality as missing
   solely because QA testing failed.

9. Do not downgrade implementation status
   because of:

   - QA pending
   - Retesting pending
   - Deployment pending
   - Documentation missing
   - Business confirmation pending

10. Do not invent:

    - Methods
    - Services
    - API endpoints
    - Selectors
    - Components
    - Permissions

11. If source files are truncated or
    relevant dependencies are missing,
    reduce confidence appropriately.

12. If evidence cannot establish whether
    functionality exists, use UNKNOWN.

==================================================
HISTORY AND DATA RULES
==================================================

For history-related tickets, distinguish:

- Source data availability
- Backend history preservation
- API response mapping
- Angular table configuration
- Angular rendering

Example:

A source file contains:

textColumn(
    'householdIncomeGroupUpdatedDate',
    'Household Income Update Date'
)

This proves:

The table column mapping exists.

It does NOT prove:

- Previous values are preserved.
- History API returns previous values.
- Deleted values are displayed correctly.

If those behaviors are not verified:

Add them to requires_verification.

Do not invent a missing logging mechanism.

==================================================
RBAC RULES
==================================================

For RBAC tickets, evaluate only the
permissions and roles required by Jira.

Examples:

- Role mapping exists
- Permission configuration exists
- Add restriction exists
- Edit restriction exists
- Delete restriction exists
- Read-only view behavior exists

Do not require RBAC functionality
for unrelated history or data tickets.

==================================================
OUTPUT REQUIREMENTS
==================================================

Return ONLY valid JSON.

No Markdown.
No code fences.
No additional explanations.

Required structure:

{{
  "status": "UNKNOWN",
  "reason": "",
  "implemented_features": [],
  "missing_features": [],
  "requires_verification": [],
  "evidence": [],
  "confidence_score": 0
}}

Allowed status values:

IMPLEMENTED
PARTIALLY_IMPLEMENTED
NOT_IMPLEMENTED
UNKNOWN

Confidence score must be an integer
between 0 and 100.

Only list confirmed missing functionality
under missing_features.

Use requires_verification for unresolved
questions or incomplete evidence.
"""

    # --------------------------------------------------------
    # 5. Invoke LLM
    # --------------------------------------------------------

    response = llm.invoke(prompt)

    parsed = parse_json_response(
        str(response.content)
    )

    # --------------------------------------------------------
    # 6. Validate LLM Output
    # --------------------------------------------------------

    if not parsed:

        report = build_report(
            status="UNKNOWN",
            reason=(
                "The implementation assessment "
                "could not be parsed."
            ),
            implemented_features=[],
            missing_features=[],
            requires_verification=[
                "Review the implementation assessment.",
                "Verify source-code evidence."
            ],
            evidence=[],
            confidence=0
        )

        return {
            "implementation_status": report
        }

    status = normalize_status(
        parsed.get("status", "UNKNOWN")
    )

    reason = str(
        parsed.get("reason", "")
    ).strip()

    implemented_features = normalize_list(
        parsed.get("implemented_features", [])
    )

    missing_features = normalize_list(
        parsed.get("missing_features", [])
    )

    requires_verification = normalize_list(
        parsed.get("requires_verification", [])
    )

    evidence = normalize_list(
        parsed.get("evidence", [])
    )

    try:
        confidence = int(
            parsed.get("confidence_score", 0)
        )

    except (ValueError, TypeError):
        confidence = 0

    confidence = max(
        0,
        min(100, confidence)
    )

    # --------------------------------------------------------
    # 7. Prevent Contradictory Results
    # --------------------------------------------------------

    if (
        status == "IMPLEMENTED"
        and missing_features
    ):

        status = "UNKNOWN"

        requires_verification.append(
            "Assessment reports missing features "
            "despite marking implementation complete."
        )

    if (
        status == "NOT_IMPLEMENTED"
        and implemented_features
    ):

        status = "UNKNOWN"

        requires_verification.append(
            "Assessment reports implemented features "
            "despite marking implementation absent."
        )

    # --------------------------------------------------------
    # 8. Build Markdown Report
    # --------------------------------------------------------

    report = build_report(
        status=status,
        reason=reason,
        implemented_features=implemented_features,
        missing_features=missing_features,
        requires_verification=requires_verification,
        evidence=evidence,
        confidence=confidence
    )

    # --------------------------------------------------------
    # 9. Logging
    # --------------------------------------------------------

    print(
        "Implementation Status:",
        status
    )

    print(
        "Implementation Confidence:",
        confidence
    )

    print(
        "Implemented Features:",
        len(implemented_features)
    )

    print(
        "Missing Features:",
        len(missing_features)
    )

    print(
        "Requires Verification:",
        len(requires_verification)
    )

    # --------------------------------------------------------
    # 10. Return State Update
    # --------------------------------------------------------

    return {
        "implementation_status": report
    }