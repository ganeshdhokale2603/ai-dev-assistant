import re
from agents.llm import llm


VALID_VERDICTS = {
    "SAFE",
    "PARTIALLY_SAFE",
    "UNSAFE",
}


def normalize_text(value):
    return str(value or "").strip()


def extract_status(text):
    """
    Extract implementation status from Markdown.
    """

    if not isinstance(text, str):
        return "UNKNOWN"

    match = re.search(
        r"(?im)^\s*#{1,6}\s*Status\s*:?\s*\n+\s*"
        r"(Already Implemented|Partially Implemented|"
        r"Not Implemented|Implemented|Unknown)\b",
        text,
    )

    if not match:
        return "UNKNOWN"

    status = match.group(1).upper().replace(" ", "_")

    if status == "ALREADY_IMPLEMENTED":
        return "IMPLEMENTED"

    return status


def get_validation_status(state):
    """
    Read deterministic hallucination validation.
    """

    validation = state.get(
        "hallucination_validation",
        {}
    )

    if not isinstance(validation, dict):
        return "UNKNOWN", "UNKNOWN", {}

    status = normalize_text(
        validation.get("validation_status", "UNKNOWN")
    ).upper()

    verdict = normalize_text(
        validation.get("final_verdict", "UNKNOWN")
    ).upper()

    return status, verdict, validation


def get_patch_status(state):
    """
    Read patch validation information.
    """

    validation = state.get(
        "patch_validation",
        {}
    )

    if not isinstance(validation, dict):
        return "UNKNOWN", {}

    return (
        normalize_text(
            validation.get("status", "UNKNOWN")
        ).upper(),
        validation
    )


def check_permissions(state):
    """
    Detect literal permission checks using
    unknown permissions or role names.
    """

    known_permissions = set(
        state.get("discovered_permissions", [])
    )

    known_roles = set(
        state.get("discovered_roles", [])
    )

    generated_text = "\n".join([
        normalize_text(state.get("suggested_code", "")),
        normalize_text(state.get("patch_suggestions", "")),
    ])

    pattern = re.compile(
        r"""permissionService\s*\.\s*can\s*
        \(\s*(['"])([^'"]+)\1\s*\)""",
        re.VERBOSE,
    )

    invalid_permissions = []
    roles_used_as_permissions = []

    for match in pattern.finditer(generated_text):

        permission = match.group(2)

        if permission in known_roles:
            roles_used_as_permissions.append(permission)

        elif permission not in known_permissions:
            invalid_permissions.append(permission)

    return {
        "invalid_permissions": sorted(
            set(invalid_permissions)
        ),
        "roles_used_as_permissions": sorted(
            set(roles_used_as_permissions)
        ),
    }


def build_blocked_report(
    reason,
    validation,
    permission_checks,
):
    """
    Build a deterministic rejection report.
    """

    return f"""
# Review Report

# Confidence Score

Not assessed

# Valid Findings

Not established.

# Unsupported Claims

{validation}

# Invalid RBAC Usage

{permission_checks}

# Missing Evidence

Review generated changes against actual source code.

# Recommended Action

Do not use the generated implementation plan
until the identified validation failures are resolved.

# Final Verdict

NOT_SUPPORTED

# Justification

{reason}
""".strip()


def review_plan(state):

    print("✅ Review Plan Node")

    implementation_status = state.get(
        "implementation_status",
        ""
    )

    gap_analysis = state.get(
        "gap_analysis",
        ""
    )

    implementation_plan = state.get(
        "implementation_plan",
        ""
    )

    test_cases = state.get(
        "test_cases",
        ""
    )

    status = extract_status(implementation_status)

    if status == "UNKNOWN":
        status = extract_status(gap_analysis)

    validation_status, final_verdict, validation = (
        get_validation_status(state)
    )

    patch_status, patch_validation = (
        get_patch_status(state)
    )

    permission_checks = check_permissions(state)

    # ==================================================
    # 1. Block Confirmed Invalid Permissions
    # ==================================================

    if (
        permission_checks["invalid_permissions"]
        or permission_checks["roles_used_as_permissions"]
    ):

        return {
            "review_report": build_blocked_report(
                reason=(
                    "Generated code contains invalid permission "
                    "references or roles used as permissions."
                ),
                validation=validation,
                permission_checks=permission_checks,
            )
        }

    # ==================================================
    # 2. Block Failed Hallucination Validation
    # ==================================================

    if (
        validation_status == "FAILED"
        or final_verdict == "UNSAFE"
    ):

        return {
            "review_report": build_blocked_report(
                reason=(
                    "Generated code failed hallucination "
                    "validation."
                ),
                validation=validation,
                permission_checks=permission_checks,
            )
        }

    # ==================================================
    # 3. Determine Review Safety
    # ==================================================

    requires_review = (
        validation_status != "PASSED"
        or final_verdict != "SAFE"
    )

    # Patch proposals are never automatically
    # considered implementation-ready.

    if patch_status in {
        "REQUIRES_REVIEW",
        "PROPOSED_REQUIRES_REVIEW",
    }:
        requires_review = True

    # ==================================================
    # 4. Build LLM Review Prompt
    # ==================================================

    prompt = f"""
You are a Senior Angular Architect,
Technical Lead, QA Reviewer, and Code Reviewer.

Review the implementation plan for accuracy,
evidence quality, and safety.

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

{implementation_status}

==================================================
NORMALIZED IMPLEMENTATION STATUS
==================================================

{status}

==================================================
GAP ANALYSIS
==================================================

{gap_analysis}

==================================================
ROOT CAUSE ANALYSIS
==================================================

{state.get("root_cause_analysis", "")}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{state.get("jira_comment_analysis", "")}

==================================================
SOURCE CODE
==================================================

{state.get("code_context", [])}

==================================================
TICKET-SPECIFIC EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
KNOWN PERMISSIONS
==================================================

{state.get("discovered_permissions", [])}

==================================================
KNOWN ROLES
==================================================

{state.get("discovered_roles", [])}

==================================================
CODE CHANGE SUGGESTIONS
==================================================

{state.get("code_changes", "")}

==================================================
GENERATED CODE
==================================================

{state.get("suggested_code", "")}

==================================================
PATCH SUGGESTIONS
==================================================

{state.get("patch_suggestions", "")}

==================================================
PATCH VALIDATION
==================================================

{patch_validation}

==================================================
HALLUCINATION VALIDATION
==================================================

{validation}

==================================================
IMPLEMENTATION PLAN
==================================================

{implementation_plan}

==================================================
QA TEST CASES
==================================================

{test_cases}

==================================================
CRITICAL REVIEW RULES
==================================================

1. Review every implementation recommendation
   against actual source-code evidence.

2. Do not assume a method exists merely because
   it appears in generated code.

3. Do not assume a file exists unless it is
   present in the supplied source-code context.

4. Do not invent services, selectors,
   components, permissions, or API endpoints.

5. Distinguish:

   VERIFIED:
   Supported by supplied evidence.

   UNVERIFIED:
   Cannot be confirmed from loaded source.

   PROPOSED_NEW:
   Explicitly proposed new implementation.

   INVALID:
   Contradicts verified definitions.

6. A reproduced defect does not prove
   that functionality is missing.

7. A field appearing in a table configuration
   proves the mapping exists, not that the
   business behavior works end-to-end.

8. Do not recommend adding functionality
   that is already implemented.

9. Do not classify QA feedback, deployment
   status, or documentation as missing functionality.

10. Do not claim tests passed unless actual
    test execution results are supplied.

==================================================
HISTORY VALIDATION RULES
==================================================

For history-related tickets:

- Verify source-data availability.
- Verify backend history preservation.
- Verify API response mapping.
- Verify Angular table configuration.
- Verify UI rendering.

Do not conclude history functionality
is missing merely because a defect exists.

Do not recommend filtering historical records
when current field values are null.

Attribute-level deletion may intentionally
set the current value to null.

Previous historical values may still need
to remain available.

If evidence is incomplete, classify the
recommendation as requiring verification.

==================================================
RBAC VALIDATION RULES
==================================================

Roles are not permissions.

Invalid examples:

permissionService.can('ReadOnly')
permissionService.can('Admin')
permissionService.can('FullUpdate')

Valid examples, only if discovered:

permissionService.can('fullAccess')
permissionService.can('contactAdd')
permissionService.can('contactUpdate')
permissionService.can('contactDelete')

==================================================
QA TEST VALIDATION
==================================================

Verify that QA scenarios:

1. Match Jira requirements.
2. Include relevant reproduction steps.
3. Do not depend on invented implementation.
4. Distinguish expected from observed behavior.
5. Do not claim tests were executed.
6. Cover unresolved business behavior.
7. Include regression scenarios when relevant.

==================================================
VALIDATION STATUS
==================================================

Hallucination Validation:
{validation_status}

Hallucination Verdict:
{final_verdict}

Additional Review Required:
{requires_review}

==================================================
OUTPUT FORMAT
==================================================

# Confidence Score

0-100

# Valid Findings

List evidence-supported findings.

# Unsupported Claims

List invented or unsupported references.

# Invalid RBAC Usage

List invalid permission usage.

# Incorrect Root Cause Assumptions

List conclusions unsupported by evidence.

# Already Implemented

List recommendations that duplicate existing code.

# Missing Evidence

List required source or API evidence.

# QA Test Review

Identify valid and unsupported test scenarios.

# Recommended Corrections

List specific corrections.

# Final Verdict

Choose exactly one:

SUPPORTED
PARTIALLY_SUPPORTED
NOT_SUPPORTED

# Justification

Explain the verdict using evidence only.

IMPORTANT:

Do not mark the plan SUPPORTED if
required implementation evidence is missing.

Do not treat unverified patches as approved code.
"""

    response = llm.invoke(prompt)

    review = normalize_text(response.content)

    # ==================================================
    # 5. Enforce Conservative Review Verdict
    # ==================================================

    if not review:

        return {
            "review_report": """
# Review Report

# Final Verdict

NOT_SUPPORTED

# Justification

The review response was empty.
Additional investigation is required.
""".strip()
        }

    # Extract the explicit final verdict section.
    verdict_match = re.search(
        r"(?im)^#{1,6}\s*Final Verdict\s*:?\s*\n+\s*"
        r"(SUPPORTED|PARTIALLY_SUPPORTED|NOT_SUPPORTED)\b",
        review,
    )

    llm_verdict = (
        verdict_match.group(1)
        if verdict_match
        else "NOT_SUPPORTED"
    )

    # Deterministic uncertainty overrides
    # an overly optimistic LLM verdict.

    if requires_review and llm_verdict == "SUPPORTED":

        llm_verdict = "PARTIALLY_SUPPORTED"

    # Replace the existing verdict if found.
    if verdict_match:

        review = (
            review[:verdict_match.start(1)]
            + llm_verdict
            + review[verdict_match.end(1):]
        )

    else:

        review += (
            "\n\n# Final Verdict\n\n"
            + llm_verdict
        )

    print(
        "Review Plan Verdict:",
        llm_verdict
    )

    return {
        "review_report": review
    }