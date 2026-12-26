from agents.llm import llm


# ============================================================
# Constants
# ============================================================

VALID_RESOLUTIONS = {
    "IMPLEMENTED",
    "PARTIALLY_IMPLEMENTED",
    "NOT_IMPLEMENTED",
    "UNKNOWN",
}

VALID_VALIDATION_STATUSES = {
    "PASSED",
    "FAILED",
    "REQUIRES_REVIEW",
    "NOT_APPLICABLE",
    "UNKNOWN",
}

NO_PATCH_STATUSES = {
    "NO_PATCH_REQUIRED",
    "REQUIRES_REVIEW",
    "NOT_APPLICABLE",
    "ADDITIONAL_INVESTIGATION_REQUIRED",
    "ADDITIONAL_CODE_SEARCH_REQUIRED",
}


# ============================================================
# Helper Functions
# ============================================================

def normalize_status(value, allowed_values):
    """
    Normalize a structured status value.

    Unknown or invalid values become UNKNOWN.
    """

    if not isinstance(value, str):
        return "UNKNOWN"

    status = value.strip().upper()

    if status in allowed_values:
        return status

    return "UNKNOWN"


def build_pr_status(
    status,
    reason,
    recommended_action
):
    """
    Generate a consistent Markdown status report.
    """

    return f"""
# PR Status

{status}

# Reason

{reason}

# Recommended Action

{recommended_action}
""".strip()


def extract_file_paths(files):
    """
    Extract file paths from Git analysis results.

    Supports:
    - List of strings
    - List of dictionaries containing a 'file' key
    - List of dictionaries containing a 'path' key
    """

    paths = []

    if not isinstance(files, list):
        return paths

    for item in files:

        if isinstance(item, str):

            if item.strip():
                paths.append(item.strip())

        elif isinstance(item, dict):

            file_path = (
                item.get("file")
                or item.get("path")
            )

            if (
                isinstance(file_path, str)
                and file_path.strip()
            ):
                paths.append(file_path.strip())

    return list(dict.fromkeys(paths))


def build_pr_result(
    status,
    reason,
    recommended_action
):
    """
    Build a consistent LangGraph PR response.

    Used when PR generation must be skipped.
    """

    return {
        "pr_title": "",
        "pr_description": build_pr_status(
            status=status,
            reason=reason,
            recommended_action=recommended_action
        )
    }


# ============================================================
# Main Node
# ============================================================

def generate_pr(state):
    """
    Generate an Azure DevOps Pull Request draft.

    A PR draft is generated only when:

    1. Implementation work is required.
    2. A verified patch proposal exists.
    3. Hallucination validation passes.
    4. Actual Git changes are available.

    This function does not create a Pull Request.
    """

    print("✅ Generate PR Node")

    # ========================================================
    # 1. Read Structured State
    # ========================================================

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

    resolution_status = normalize_status(
        state.get("resolution_status"),
        VALID_RESOLUTIONS
    )

    defect_status = str(
        state.get("defect_status", "UNKNOWN")
    ).strip().upper()

    implementation_status = state.get(
        "implementation_status",
        ""
    )

    jira_comment_analysis = state.get(
        "jira_comment_analysis",
        ""
    )

    implementation_plan = state.get(
        "implementation_plan",
        ""
    )

    code_changes = state.get(
        "code_changes",
        ""
    )

    patch_suggestions = state.get(
        "patch_suggestions",
        ""
    )

    test_cases = state.get(
        "test_cases",
        ""
    )

    evidence_list = state.get(
        "evidence_list",
        []
    )

    # ========================================================
    # 2. Read Hallucination Validation
    # ========================================================

    validation = state.get(
        "hallucination_validation"
    ) or {}

    if not isinstance(validation, dict):
        validation = {}

    validation_status = normalize_status(
        validation.get("validation_status"),
        VALID_VALIDATION_STATUSES
    )

    final_verdict = str(
        validation.get(
            "final_verdict",
            "UNKNOWN"
        )
    ).strip().upper()

    # ========================================================
    # 3. Read Patch Validation
    # ========================================================

    patch_validation = state.get(
        "patch_validation"
    ) or {}

    if not isinstance(patch_validation, dict):
        patch_validation = {}

    patch_status = str(
        patch_validation.get(
            "status",
            "UNKNOWN"
        )
    ).strip().upper()

    verified_patch_files = patch_validation.get(
        "verified_files",
        []
    )

    if not isinstance(verified_patch_files, list):
        verified_patch_files = []

    verified_patch_files = [
        file_path
        for file_path in verified_patch_files
        if isinstance(file_path, str)
        and file_path.strip()
    ]

    # ========================================================
    # 4. Read Git Information
    # ========================================================

    git_branch = state.get(
        "git_branch",
        ""
    )

    changed_files = extract_file_paths(
        state.get(
            "changed_files",
            []
        )
    )

    modified_files = extract_file_paths(
        state.get(
            "modified_files",
            []
        )
    )

    # Keep committed and uncommitted changes separate.

    git_files = list(
        dict.fromkeys(
            changed_files + modified_files
        )
    )

    # ========================================================
    # 5. Handle Implemented Tickets
    # ========================================================

    if resolution_status == "IMPLEMENTED":

        if defect_status == "REPRODUCED":

            print(
                "PR skipped: implementation exists, "
                "but defect is reproduced."
            )

            return build_pr_result(
                status="INVESTIGATION_REQUIRED",
                reason=(
                    "The available analysis indicates that "
                    "the required functionality exists, "
                    "but the reported defect is still reproducible."
                ),
                recommended_action=(
                    "Investigate the reproduction steps, "
                    "API response, data mapping, and UI behaviour "
                    "before proposing additional code changes."
                )
            )

        print(
            "PR skipped: implementation already exists."
        )

        return build_pr_result(
            status="NO_PR_REQUIRED",
            reason=(
                "The available source-code analysis indicates "
                "that the Jira requirement is already implemented."
            ),
            recommended_action=(
                "Complete QA validation and confirm "
                "the expected behaviour before ticket closure."
            )
        )

    # ========================================================
    # 6. Handle Unknown Resolution
    # ========================================================

    if resolution_status == "UNKNOWN":

        print(
            "PR skipped: implementation status unknown."
        )

        return build_pr_result(
            status="INVESTIGATION_REQUIRED",
            reason=(
                "The implementation status cannot be "
                "determined from the available evidence."
            ),
            recommended_action=(
                "Complete source-code investigation "
                "and verify the missing requirements "
                "before preparing a Pull Request."
            )
        )

    # ========================================================
    # 7. Check Whether a Verified Patch Exists
    # ========================================================

    no_verified_patch = (
        not verified_patch_files
        and patch_status in NO_PATCH_STATUSES
    )

    if no_verified_patch:

        print(
            "PR skipped: no verified patch available."
        )

        return build_pr_result(
            status="PR_NOT_READY",
            reason=(
                "No verified implementation changes "
                "are available for this ticket."
            ),
            recommended_action=(
                "Complete the outstanding investigation, "
                "confirm the root cause, and verify "
                "the required code changes before "
                "preparing a Pull Request."
            )
        )

    # ========================================================
    # 8. Handle Missing or Inconsistent Patch Evidence
    # ========================================================

    if not verified_patch_files:

        print(
            "PR skipped: patch verification is incomplete."
        )

        return build_pr_result(
            status="VALIDATION_REQUIRED",
            reason=(
                "Patch verification is incomplete. "
                "No verified patch files are available."
            ),
            recommended_action=(
                "Review patch generation and source-code "
                "verification before preparing a Pull Request."
            )
        )

    if patch_status != "PROPOSED_REQUIRES_REVIEW":

        print(
            "PR skipped: patch status is inconsistent."
        )

        return build_pr_result(
            status="VALIDATION_REQUIRED",
            reason=(
                "Verified patch files were reported, "
                "but the patch status is not a valid "
                "proposed-patch status."
            ),
            recommended_action=(
                "Review patch validation results "
                "and confirm the proposed changes."
            )
        )

    # ========================================================
    # 9. Validate Generated Changes
    # ========================================================

    if (
        validation_status != "PASSED"
        or final_verdict != "SAFE"
    ):

        print(
            "PR skipped: generated changes "
            "have not passed validation."
        )

        return build_pr_result(
            status="VALIDATION_REQUIRED",
            reason=(
                "The proposed implementation has not "
                "passed hallucination validation."
            ),
            recommended_action=(
                "Review unverified files, methods, "
                "services, permissions, and patch suggestions. "
                "Correct the findings and rerun validation."
            )
        )

    # ========================================================
    # 10. Check Whether Actual Git Changes Exist
    # ========================================================

    if not git_files:

        print(
            "PR skipped: no Git changes available."
        )

        return build_pr_result(
            status="IMPLEMENTATION_REQUIRED",
            reason=(
                "A patch proposal exists, but no actual "
                "changed files were supplied by Git analysis."
            ),
            recommended_action=(
                "Implement and test the required changes, "
                "then review the actual Git diff before "
                "preparing a Pull Request."
            )
        )

    # ========================================================
    # 11. Generate PR Draft
    # ========================================================

    prompt = f"""
You are a Senior Angular Developer,
Technical Lead, and Azure DevOps PR Reviewer.

Create a professional Pull Request draft.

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
RESOLUTION STATUS
==================================================

{resolution_status}

==================================================
DEFECT STATUS
==================================================

{defect_status}

==================================================
IMPLEMENTATION STATUS
==================================================

{implementation_status}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{jira_comment_analysis}

==================================================
IMPLEMENTATION PLAN
==================================================

{implementation_plan}

==================================================
CODE CHANGE SUGGESTIONS
==================================================

{code_changes}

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
SOURCE CODE EVIDENCE
==================================================

{evidence_list}

==================================================
CURRENT GIT BRANCH
==================================================

{git_branch}

==================================================
GIT CHANGED FILES
==================================================

{changed_files}

==================================================
GIT MODIFIED FILES
==================================================

{modified_files}

==================================================
TEST CASES
==================================================

{test_cases}

==================================================
CRITICAL RULES
==================================================

1. Generate a PR DRAFT only.

2. Do not claim a Pull Request was created.

3. Do not invent changed files.

4. Only list files provided in the Git changed
   or modified file lists.

5. Do not claim suggested patches were applied
   unless actual Git changes support that claim.

6. Do not claim tests passed unless execution
   results explicitly confirm successful testing.

7. Distinguish:

   - Changes identified in Git
   - Proposed implementation changes
   - Testing recommendations

8. Do not invent:

   - API endpoints
   - Methods
   - Services
   - Permissions
   - Components

9. Keep the description concise and suitable
   for Azure DevOps.

10. If the available evidence does not establish
    what changed, state that the change details
    require verification.

11. Do not claim that a verified patch proposal
    has been applied to the repository.

12. Do not claim that the Git changes implement
    the proposed patch unless the supplied Git
    evidence supports that relationship.

==================================================
OUTPUT FORMAT
==================================================

# PR Title

Provide a concise title referencing the Jira ticket.

# Business Problem

Explain the issue being addressed.

# Changes Identified in Git

List only files supported by Git information.

# Implementation Summary

Summarize supported implementation changes.

# Testing Performed

List only tests with confirmed execution evidence.

If no test results were supplied, write:

Not verified.

# Recommended Testing

List relevant QA and regression scenarios.

# Risks

List evidence-supported risks.

# Deployment Notes

Include only verified deployment requirements.
"""

    response = llm.invoke(prompt)

    pr_description = str(
        response.content or ""
    ).strip()

    # ========================================================
    # 12. Return PR Draft
    # ========================================================

    return {
        "pr_title": (
            f"{ticket} - {jira_summary}"
        ).strip(" -"),

        "pr_description": pr_description
    }