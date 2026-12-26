import json

from agents.llm import llm


# ============================================================
# Configuration
# ============================================================

MAX_EVIDENCE_ITEMS = 40
MAX_SOURCE_FILES = 10
MAX_SOURCE_CHARACTERS = 8000


# ============================================================
# Helper Functions
# ============================================================

def parse_json_response(content):
    """
    Parse JSON returned by the LLM.
    Supports plain JSON and Markdown code fences.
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


def format_evidence(evidence_list):
    """
    Prepare ticket-specific evidence.
    """

    formatted = []

    for item in evidence_list[:MAX_EVIDENCE_ITEMS]:

        if not isinstance(item, dict):
            continue

        formatted.append({
            "file": item.get("file", ""),
            "line": item.get("line", 0),
            "evidence": item.get("evidence", ""),
            "context": item.get("context", ""),
        })

    return json.dumps(
        formatted,
        ensure_ascii=False,
        indent=2
    )


def format_source_context(code_context):
    """
    Prepare limited source-code context.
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


def format_test_cases(test_cases):
    """
    Convert structured test cases into Markdown.
    """

    if not test_cases:
        return "No test cases generated."

    sections = []

    for index, test in enumerate(
        test_cases,
        start=1
    ):

        if not isinstance(test, dict):
            continue

        title = test.get(
            "title",
            f"Test Case {index}"
        )

        category = test.get(
            "category",
            "VALIDATION"
        )

        priority = test.get(
            "priority",
            "MEDIUM"
        )

        preconditions = test.get(
            "preconditions",
            []
        )

        steps = test.get(
            "steps",
            []
        )

        expected_result = test.get(
            "expected_result",
            ""
        )

        reference = test.get(
            "requirement_reference",
            ""
        )

        sections.append(
            f"""
## Test Case {index}: {title}

Category: {category}

Priority: {priority}

### Preconditions

{format_bullets(preconditions)}

### Test Steps

{format_numbered_steps(steps)}

### Expected Result

{expected_result}

### Requirement Reference

{reference}

### Execution Status

NOT_EXECUTED
"""
        )

    return "\n".join(sections)


def format_bullets(items):

    if not isinstance(items, list) or not items:
        return "None"

    return "\n".join(
        f"- {item}"
        for item in items
    )


def format_numbered_steps(items):

    if not isinstance(items, list) or not items:
        return "No steps specified."

    return "\n".join(
        f"{index}. {step}"
        for index, step in enumerate(
            items,
            start=1
        )
    )


# ============================================================
# Main LangGraph Node
# ============================================================

def generate_tests(state):

    print("✅ Generate Tests Node")

    # --------------------------------------------------------
    # 1. Read State
    # --------------------------------------------------------

    ticket = state.get(
        "ticket",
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

    jira_comment_analysis = state.get(
        "jira_comment_analysis",
        ""
    )

    implementation_status = state.get(
        "implementation_status",
        ""
    )

    gap_analysis = state.get(
        "gap_analysis",
        ""
    )

    root_cause_analysis = state.get(
        "root_cause_analysis",
        ""
    )

    implementation_plan = state.get(
        "implementation_plan",
        ""
    )

    evidence_list = state.get(
        "evidence_list",
        []
    )

    code_context = state.get(
        "code_context",
        []
    )

    regression_summary = state.get(
        "regression_summary",
        ""
    )

    # --------------------------------------------------------
    # 2. Prepare Evidence
    # --------------------------------------------------------

    evidence_context = format_evidence(
        evidence_list
    )

    source_context = format_source_context(
        code_context
    )

    # --------------------------------------------------------
    # 3. Build QA Prompt
    # --------------------------------------------------------

    prompt = f"""
You are a Senior QA Lead,
Angular Test Engineer,
and Software Quality Reviewer.

Generate practical QA test cases for this Jira ticket.

==================================================
TICKET
==================================================

{ticket}

==================================================
JIRA SUMMARY
==================================================

{jira_summary}

==================================================
JIRA DESCRIPTION
==================================================

{jira_description}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{jira_comment_analysis}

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
IMPLEMENTATION PLAN
==================================================

{implementation_plan}

==================================================
REGRESSION ANALYSIS
==================================================

{regression_summary}

==================================================
TICKET-SPECIFIC EVIDENCE
==================================================

{evidence_context}

==================================================
SOURCE CODE
==================================================

{source_context}

==================================================
PURPOSE
==================================================

Generate QA scenarios based on:

1. Actual Jira requirements
2. Reproduction steps
3. Acceptance criteria
4. Existing implementation evidence
5. Confirmed gaps
6. Outstanding verification requirements

==================================================
CRITICAL QA RULES
==================================================

1. Do not assume generated code has been applied.

2. Do not claim tests have passed.

3. All generated test cases must have:

   - Scenario
   - Preconditions
   - Steps
   - Expected result
   - Requirement reference

4. Distinguish expected behavior from
   currently observed behavior.

5. Do not invent API endpoints,
   methods, selectors, or services.

6. If the root cause is unknown,
   generate investigation and reproduction tests.

7. If implementation exists,
   generate regression validation tests.

8. If implementation is incomplete,
   generate tests for confirmed missing functionality.

9. Do not repeat unsupported implementation
   recommendations from the implementation plan.

10. Every test must be traceable to
    Jira requirements or source-code evidence.

11. Use realistic, reproducible test steps.

12. Do not include test results that
    have not actually been executed.

==================================================
HISTORY AND DELETION RULES
==================================================

For history-related defects:

- Verify original values are saved.
- Verify updates preserve historical values.
- Verify attribute-level deletion behavior.
- Verify previous values remain available in history.
- Verify history API responses.
- Verify Angular history-table rendering.
- Verify audit metadata where required.

IMPORTANT:

Attribute-level deletion may intentionally
set the current value to null.

Do not assume historical records
should disappear when current values are null.

Do not recommend filtering out
historical records containing null values.

==================================================
RBAC RULES
==================================================

For RBAC tickets:

- Verify role mapping.
- Verify permissions.
- Verify Add restrictions.
- Verify Edit restrictions.
- Verify Delete restrictions.
- Verify ReadOnly view behavior.

Only generate RBAC scenarios when
relevant to the Jira requirement.

==================================================
TEST CATEGORIES
==================================================

Choose from:

FUNCTIONAL
REGRESSION
REPRODUCTION
INVESTIGATION
RBAC
API_VALIDATION

==================================================
OUTPUT REQUIREMENTS
==================================================

Return ONLY valid JSON.

No Markdown.
No code fences.
No additional explanations.

Required structure:

{{
  "summary": "",
  "test_cases": [
    {{
      "title": "",
      "category": "FUNCTIONAL",
      "priority": "HIGH",
      "preconditions": [],
      "steps": [],
      "expected_result": "",
      "requirement_reference": ""
    }}
  ],
  "requires_verification": []
}}

Generate 5 to 10 meaningful test cases.

Avoid duplicate scenarios.

Do not invent missing implementation.
"""

    # --------------------------------------------------------
    # 4. Invoke LLM
    # --------------------------------------------------------

    response = llm.invoke(prompt)

    parsed = parse_json_response(
        str(response.content)
    )

    # --------------------------------------------------------
    # 5. Handle Invalid Response
    # --------------------------------------------------------

    if not parsed:

        return {
            "test_cases": """
# QA Test Cases

ADDITIONAL_INVESTIGATION_REQUIRED

The QA test-generation response could not
be parsed.

Recommended Action:

Review the Jira requirements and
generate test cases after verifying evidence.
""".strip()
        }

    # --------------------------------------------------------
    # 6. Validate Test Cases
    # --------------------------------------------------------

    test_cases = parsed.get(
        "test_cases",
        []
    )

    if not isinstance(test_cases, list):
        test_cases = []

    valid_categories = {
        "FUNCTIONAL",
        "REGRESSION",
        "REPRODUCTION",
        "INVESTIGATION",
        "RBAC",
        "API_VALIDATION",
    }

    valid_priorities = {
        "HIGH",
        "MEDIUM",
        "LOW",
    }

    validated_tests = []

    seen_titles = set()

    for test in test_cases:

        if not isinstance(test, dict):
            continue

        title = str(
            test.get("title", "")
        ).strip()

        if not title:
            continue

        normalized_title = title.lower()

        if normalized_title in seen_titles:
            continue

        seen_titles.add(normalized_title)

        category = str(
            test.get("category", "FUNCTIONAL")
        ).upper()

        if category not in valid_categories:
            category = "FUNCTIONAL"

        priority = str(
            test.get("priority", "MEDIUM")
        ).upper()

        if priority not in valid_priorities:
            priority = "MEDIUM"

        steps = test.get(
            "steps",
            []
        )

        preconditions = test.get(
            "preconditions",
            []
        )

        expected_result = str(
            test.get("expected_result", "")
        ).strip()

        requirement_reference = str(
            test.get("requirement_reference", "")
        ).strip()

        if (
            not isinstance(steps, list)
            or not steps
            or not expected_result
        ):
            continue

        if not isinstance(preconditions, list):
            preconditions = []

        validated_tests.append({
            "title": title,
            "category": category,
            "priority": priority,
            "preconditions": preconditions,
            "steps": steps,
            "expected_result": expected_result,
            "requirement_reference": requirement_reference,
        })

    # --------------------------------------------------------
    # 7. Build Markdown Report
    # --------------------------------------------------------

    report = f"""
# QA Test Cases

Ticket: {ticket}

# Summary

{parsed.get("summary", "")}

# Test Scenarios

{format_test_cases(validated_tests)}

# Requires Verification

{format_bullets(parsed.get("requires_verification", []))}

# Execution Status

NOT_EXECUTED
"""

    # --------------------------------------------------------
    # 8. Logging
    # --------------------------------------------------------

    print(
        "Generated QA Test Cases:",
        len(validated_tests)
    )

    # --------------------------------------------------------
    # 9. Return State Update
    # --------------------------------------------------------

    return {
        "test_cases": report
    }