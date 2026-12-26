import re

from agents.llm import llm


# ============================================================
# Configuration
# ============================================================

MAX_SOURCE_FILES = 15
MAX_SOURCE_CHARACTERS = 12000
MAX_EVIDENCE_ITEMS = 50


# ============================================================
# Helper Functions
# ============================================================

def extract_suggestion_status(text: str) -> str:
    """
    Extract the status from code_change_suggestions.py.

    Expected:

    # Code Change Suggestions

    Status: ADDITIONAL_INVESTIGATION_REQUIRED
    """

    if not isinstance(text, str):
        return "UNKNOWN"

    match = re.search(
        r"(?im)^\s*Status\s*:\s*"
        r"(PROPOSED|NO_CHANGES_REQUIRED|"
        r"ADDITIONAL_INVESTIGATION_REQUIRED)\s*$",
        text
    )

    if not match:
        return "UNKNOWN"

    return match.group(1).upper()


def format_source_context(code_context):
    """
    Format loaded source code for the LLM.
    """

    sections = []

    for item in code_context[:MAX_SOURCE_FILES]:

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
    Format ticket-specific evidence.
    """

    sections = []

    for item in evidence_list[:MAX_EVIDENCE_ITEMS]:

        if not isinstance(item, dict):
            continue

        sections.append(
            f"""
File:
{item.get("file", "")}

Line:
{item.get("line", 0)}

Evidence:
{item.get("evidence", "")}

Context:
{item.get("context", "")}
"""
        )

    return "\n".join(sections)


# ============================================================
# Main LangGraph Node
# ============================================================

def generate_code(state):

    print("✅ Generate Code Node")

    # --------------------------------------------------------
    # 1. Read State
    # --------------------------------------------------------

    summary = state.get(
        "summary",
        ""
    )

    jira_summary = state.get(
        "jira_summary",
        ""
    )

    jira_description = state.get(
        "jira_description",
        ""
    )

    code_context = state.get(
        "code_context",
        []
    )

    gap_analysis = state.get(
        "gap_analysis",
        ""
    )

    implementation_status = state.get(
        "implementation_status",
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

    evidence_list = state.get(
        "evidence_list",
        []
    )

    discovered_permissions = state.get(
        "discovered_permissions",
        []
    )

    # --------------------------------------------------------
    # 2. Check Code Suggestion Status
    # --------------------------------------------------------

    suggestion_status = extract_suggestion_status(
        code_changes
    )

    print(
        "Code Suggestion Status:",
        suggestion_status
    )

    # --------------------------------------------------------
    # 3. Additional Investigation Required
    # --------------------------------------------------------

    if suggestion_status == "ADDITIONAL_INVESTIGATION_REQUIRED":

        print(
            "Skipping code generation: "
            "Additional investigation required."
        )

        return {
            "suggested_code": """
# Code Generation

ADDITIONAL_INVESTIGATION_REQUIRED

No code generated.

The available evidence does not establish
a confirmed implementation gap.

Recommended Action:

1. Review Jira reproduction steps.
2. Verify the relevant API response.
3. Inspect additional source-code dependencies.
4. Confirm the root cause.
5. Rerun analysis after obtaining evidence.
""".strip()
        }

    # --------------------------------------------------------
    # 4. No Changes Required
    # --------------------------------------------------------

    if suggestion_status == "NO_CHANGES_REQUIRED":

        print(
            "Skipping code generation: "
            "No changes required."
        )

        return {
            "suggested_code": """
# Code Generation

NO_CHANGES_REQUIRED

No code generated.

The available implementation assessment
indicates that no additional development
changes are currently required.

Recommended Action:

Execute QA validation and regression testing.
""".strip()
        }

    # --------------------------------------------------------
    # 5. Unknown Suggestion Status
    # --------------------------------------------------------

    if suggestion_status != "PROPOSED":

        print(
            "Skipping code generation: "
            "Suggestion status is unknown."
        )

        return {
            "suggested_code": """
# Code Generation

ADDITIONAL_INVESTIGATION_REQUIRED

No code generated.

The code-change suggestion status
could not be verified.
""".strip()
        }

    # --------------------------------------------------------
    # 6. Verify Source Availability
    # --------------------------------------------------------

    if not code_context:

        print(
            "Skipping code generation: "
            "No source code available."
        )

        return {
            "suggested_code": """
# Code Generation

ADDITIONAL_CODE_SEARCH_REQUIRED

No source code was available
for generating verified changes.
""".strip()
        }

    # --------------------------------------------------------
    # 7. Prepare Source Evidence
    # --------------------------------------------------------

    source_code = format_source_context(
        code_context
    )

    evidence_context = format_evidence(
        evidence_list
    )

    # --------------------------------------------------------
    # 8. Generate Code
    # --------------------------------------------------------

    prompt = f"""
You are a Senior Angular Developer,
Technical Lead, and Code Reviewer.

Generate minimal, evidence-based Angular code changes.

Only generate code for confirmed implementation gaps.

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

{summary}

==================================================
IMPLEMENTATION STATUS
==================================================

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
VERIFIED CODE CHANGE SUGGESTIONS
==================================================

{code_changes}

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
CRITICAL CODE GENERATION RULES
==================================================

1. Generate code only for confirmed missing functionality.

2. Use only existing files found in SOURCE CODE.

3. Do not invent existing:

   - Methods
   - Services
   - API endpoints
   - Selectors
   - Interfaces
   - Properties
   - Permissions
   - Components

4. Every proposed change must reference an exact
   existing source-code section.

5. Do not generate code for functionality
   that is already implemented.

6. Do not generate placeholder implementations.

7. Prefer minimal changes.

8. Do not replace entire components unnecessarily.

9. Use only permissions listed in
   DISCOVERED PERMISSIONS.

10. If required source evidence is missing,
    return ADDITIONAL_CODE_SEARCH_REQUIRED.

==================================================
ROOT CAUSE VALIDATION
==================================================

Before generating code, distinguish:

1. Source data issue
2. Backend mapping issue
3. API response issue
4. UI rendering issue
5. Configuration issue

Do not assume the UI is defective
because the API returns null.

Do not assume historical logging
or retrieval functionality is missing
because QA reproduced a defect.

If the root cause cannot be established,
do not generate implementation code.

==================================================
HISTORY-SPECIFIC RULES
==================================================

Attribute-level deletion may intentionally
set the current value to null.

The previous value may still need
to remain available in history.

Do not generate code that:

- Filters historical records containing null values.
- Prevents intentional null submissions.
- Removes historical records after deletion.
- Adds fields already configured in the history table.
- Invents history API endpoints.

==================================================
OUTPUT FORMAT
==================================================

# Code Generation

Status:

PROPOSED

File:

<Existing verified file>

Existing Code:

<Exact source-code snippet>

Proposed Code:

<Minimal replacement code>

Reason:

<Confirmed implementation gap>

Supporting Evidence:

<File and source-code evidence>

Tests Required:

<Relevant test scenarios>

If evidence is insufficient, return:

ADDITIONAL_INVESTIGATION_REQUIRED

Do not invent code.
"""

    response = llm.invoke(prompt)

    generated_code = str(
        response.content or ""
    ).strip()

    # --------------------------------------------------------
    # 9. Handle Empty LLM Response
    # --------------------------------------------------------

    if not generated_code:

        return {
            "suggested_code": """
# Code Generation

ADDITIONAL_INVESTIGATION_REQUIRED

No code generated because the LLM
returned an empty response.
""".strip()
        }

    print(
        "Code Generation Completed"
    )

    # --------------------------------------------------------
    # 10. Return State Update
    # --------------------------------------------------------

    return {
        "suggested_code": generated_code
    }