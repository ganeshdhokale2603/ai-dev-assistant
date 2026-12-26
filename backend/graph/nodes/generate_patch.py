import json
import re
from pathlib import PureWindowsPath

from agents.llm import llm
from graph.nodes.create_plan import extract_status


def normalize_path(path):
    return str(path).replace("\\", "/").lower().strip()


def get_implementation_status(state):
    """
    Determine status using fields available before
    ticket_resolution_checker executes.
    """

    status = extract_status(
        state.get("implementation_status", "")
    )

    if status == "UNKNOWN":
        status = extract_status(
            state.get("gap_analysis", "")
        )

    return status


def parse_json_response(content):
    """
    Parse JSON from an LLM response.
    """

    if not content:
        return {}

    content = content.strip()

    if content.startswith("```json"):
        content = content[7:].strip()

    elif content.startswith("```"):
        content = content[3:].strip()

    if content.endswith("```"):
        content = content[:-3].strip()

    try:
        result = json.loads(content)
        return result if isinstance(result, dict) else {}

    except (json.JSONDecodeError, TypeError):
        return {}


def generate_patch(state):

    print("✅ Generate Patch Node")

        # ==================================================
    # Skip Patch Generation When Investigation Is Required
    # ==================================================

    code_changes = state.get("code_changes", "")

    if (
        "Status: ADDITIONAL_INVESTIGATION_REQUIRED"
        in code_changes
    ):

        print(
            "Skipping patch generation: "
            "Additional investigation required."
        )

        return {
            "patch_suggestions": (
                "# Patch Suggestions\n\n"
                "ADDITIONAL_INVESTIGATION_REQUIRED\n\n"
                "No patch generated because the "
                "implementation gap remains unverified."
            ),
            "patch_validation": {
                "status": "REQUIRES_REVIEW",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": (
                    "Code-change suggestions require "
                    "additional investigation."
                )
            }
        }

        # ==================================================
    # Skip Patch Generation When No Changes Are Required
    # ==================================================

    if "Status: NO_CHANGES_REQUIRED" in code_changes:

        print(
            "Skipping patch generation: "
            "No changes required."
        )

        return {
            "patch_suggestions": (
                "# Patch Suggestions\n\n"
                "NO_PATCH_REQUIRED\n\n"
                "No implementation changes are required."
            ),
            "patch_validation": {
                "status": "NO_PATCH_REQUIRED",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": "No code changes required."
            }
        }

    status = get_implementation_status(state)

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

    gap_analysis = state.get(
        "gap_analysis",
        ""
    )

    root_cause_analysis = state.get(
        "root_cause_analysis",
        ""
    )

    # ==========================================
    # 1. Implemented Ticket
    # ==========================================

    if status == "IMPLEMENTED":

        return {
            "patch_suggestions": (
                "# Patch Suggestions\n\n"
                "NO_PATCH_REQUIRED\n\n"
                "The available evidence indicates that "
                "the required functionality is implemented.\n\n"
                "QA validation may still be required."
            ),
            "patch_validation": {
                "status": "NO_PATCH_REQUIRED",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": "Implementation appears complete."
            }
        }

    # ==========================================
    # 2. Unknown Status
    # ==========================================

    if status == "UNKNOWN":

        return {
            "patch_suggestions": (
                "# Patch Suggestions\n\n"
                "ADDITIONAL_INVESTIGATION_REQUIRED\n\n"
                "Implementation status is not established."
            ),
            "patch_validation": {
                "status": "REQUIRES_REVIEW",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": "Insufficient implementation evidence."
            }
        }

    # ==========================================
    # 3. Build Known File Map
    # ==========================================

    known_files = {}

    for item in code_context:

        if not isinstance(item, dict):
            continue

        file_path = item.get("file", "")
        content = item.get("content", "")

        if file_path and isinstance(content, str):
            known_files[
                normalize_path(file_path)
            ] = content

    if not known_files:

        return {
            "patch_suggestions": (
                "ADDITIONAL_CODE_SEARCH_REQUIRED\n\n"
                "No source files were loaded."
            ),
            "patch_validation": {
                "status": "REQUIRES_REVIEW",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": "No source code available."
            }
        }

    # ==========================================
    # 4. Generate Structured Patch Proposal
    # ==========================================

    prompt = f"""
You are a Senior Angular Developer and Code Reviewer.

Generate minimal, evidence-based patch suggestions.

JIRA SUMMARY:
{state.get("jira_summary", "")}

JIRA DESCRIPTION:
{state.get("jira_description", "")}

IMPLEMENTATION STATUS:
{status}

GAP ANALYSIS:
{gap_analysis}

ROOT CAUSE ANALYSIS:
{root_cause_analysis}

CODE CHANGE SUGGESTIONS:
{state.get("code_changes", "")}

SUGGESTED CODE:
{state.get("suggested_code", "")}

SOURCE CODE:
{code_context}

EVIDENCE:
{evidence_list}

ALLOWED PERMISSIONS:
{discovered_permissions}

CRITICAL RULES:

1. Only modify files present in SOURCE CODE.

2. Every existing_code value must be copied
   exactly from the supplied source.

3. Do not invent existing methods, services,
   variables, selectors, or API endpoints.

4. Do not invent backend API behavior.

5. Do not assume that null API values prove
   missing Angular implementation.

6. Do not generate speculative patches.

7. If the root cause is uncertain, return
   ADDITIONAL_INVESTIGATION_REQUIRED.

8. Prefer minimal changes.

9. Do not replace entire components unnecessarily.

10. Do not claim patches have been applied.

11. Clearly distinguish existing code from
    proposed replacement code.

12. Only use permission names from
    ALLOWED PERMISSIONS.

Return ONLY valid JSON.

Required structure:

{{
  "status": "PROPOSED",
  "reason": "",
  "patches": [
    {{
      "file": "",
      "existing_code": "",
      "proposed_code": "",
      "reason": "",
      "tests_required": []
    }}
  ]
}}

Allowed status values:

PROPOSED
ADDITIONAL_INVESTIGATION_REQUIRED
ADDITIONAL_CODE_SEARCH_REQUIRED

If no verified patch can be proposed,
return an empty patches array.
"""

    response = llm.invoke(prompt)

    parsed = parse_json_response(
        str(response.content)
    )

    # ==========================================
    # 5. Validate LLM Response
    # ==========================================

    if not parsed:

        return {
            "patch_suggestions": (
                "ADDITIONAL_INVESTIGATION_REQUIRED\n\n"
                "The patch response was not valid JSON."
            ),
            "patch_validation": {
                "status": "REQUIRES_REVIEW",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": "Invalid LLM response."
            }
        }

    if parsed.get("status") != "PROPOSED":

        return {
            "patch_suggestions": (
                "# Patch Suggestions\n\n"
                "ADDITIONAL_INVESTIGATION_REQUIRED\n\n"
                + str(parsed.get("reason", ""))
            ),
            "patch_validation": {
                "status": "REQUIRES_REVIEW",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": [],
                "reason": str(parsed.get("reason", ""))
            }
        }

    verified_patches = []
    unverified_files = []

    patches = parsed.get("patches", [])

    if not isinstance(patches, list):
        patches = []

    for patch in patches:

        if not isinstance(patch, dict):
            continue

        file_path = normalize_path(
            patch.get("file", "")
        )

        existing_code = patch.get(
            "existing_code",
            ""
        )

        proposed_code = patch.get(
            "proposed_code",
            ""
        )

        if (
            not file_path
            or not isinstance(existing_code, str)
            or not isinstance(proposed_code, str)
            or not existing_code.strip()
            or not proposed_code.strip()
        ):
            continue

        # Match an exact known file or a unique
        # relative-path suffix.
        matches = [
            path
            for path in known_files
            if path == file_path
            or path.endswith("/" + file_path)
        ]

        if len(matches) != 1:
            unverified_files.append(file_path)
            continue

        actual_file = matches[0]
        actual_content = known_files[actual_file]

        # Verify the original code exists exactly.
        if existing_code not in actual_content:
            unverified_files.append(file_path)
            continue

        # Avoid duplicate or no-op patches.
        if existing_code == proposed_code:
            continue

        # Verify literal permission references.
        permission_calls = re.findall(
            r"""(?:\bpermissionService)\s*\.\s*can\s*
            \(\s*['"]([^'"]+)['"]\s*\)""",
            proposed_code,
            re.VERBOSE
        )

        if any(
            permission not in discovered_permissions
            for permission in permission_calls
        ):
            unverified_files.append(file_path)
            continue

        verified_patches.append({
            "file": actual_file,
            "existing_code": existing_code,
            "proposed_code": proposed_code,
            "reason": patch.get("reason", ""),
            "tests_required": patch.get(
                "tests_required",
                []
            )
        })

    # ==========================================
    # 6. Build Result
    # ==========================================

    if not verified_patches:

        return {
            "patch_suggestions": (
                "# Patch Suggestions\n\n"
                "ADDITIONAL_INVESTIGATION_REQUIRED\n\n"
                "No patch passed source-code validation."
            ),
            "patch_validation": {
                "status": "REQUIRES_REVIEW",
                "safe_to_apply": False,
                "verified_files": [],
                "unverified_files": sorted(
                    set(unverified_files)
                ),
                "reason": (
                    "No proposed patch could be verified "
                    "against the loaded source code."
                )
            }
        }

    report_parts = [
        "# Patch Suggestions",
        "",
        "Status: PROPOSED - REQUIRES REVIEW",
        ""
    ]

    for patch in verified_patches:

        report_parts.extend([
            f"## File: {patch['file']}",
            "",
            "### Existing Code",
            "```typescript",
            patch["existing_code"],
            "```",
            "",
            "### Proposed Code",
            "```typescript",
            patch["proposed_code"],
            "```",
            "",
            "### Reason",
            str(patch["reason"]),
            "",
            "### Tests Required",
            str(patch["tests_required"]),
            ""
        ])

    return {
        "patch_suggestions": "\n".join(report_parts),
        "patch_validation": {
            "status": "PROPOSED_REQUIRES_REVIEW",
            "safe_to_apply": False,
            "verified_files": [
                patch["file"]
                for patch in verified_patches
            ],
            "unverified_files": sorted(
                set(unverified_files)
            ),
            "reason": (
                "Existing code matched loaded source. "
                "Proposed changes still require technical "
                "review, compilation, and testing."
            )
        }
    }