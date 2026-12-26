import os
import re
from pathlib import PurePath

from agents.llm import llm


# ============================================================
# Helper Functions
# ============================================================

def normalize_path(path: str) -> str:
    """
    Normalize file paths for comparison.
    Supports Windows and Unix-style separators.
    """

    return os.path.normpath(
        str(path)
    ).replace("\\", "/").lower()


def collect_known_files(state):
    """
    Collect files discovered or loaded by the workflow.
    """

    known_files = set()

    sources = [
        state.get("impacted_files", []),
        state.get("code_context", []),
        state.get("rbac_files", []),
    ]

    for source in sources:

        for item in source:

            if not isinstance(item, dict):
                continue

            file_path = item.get("file", "")

            if file_path:
                known_files.add(
                    normalize_path(file_path)
                )

    return known_files


def collect_known_methods(state):
    """
    Extract method declarations from loaded TypeScript files.

    This is a lightweight regex-based check, not a complete
    TypeScript parser.
    """

    known_methods = set()

    method_pattern = re.compile(
        r"""
        (?:
            public|
            private|
            protected|
            static|
            async
        )*
        \s*
        ([A-Za-z_$][A-Za-z0-9_$]*)
        \s*
        \([^;{}]*\)
        \s*
        (?:
            :\s*[^{}]+
        )?
        \{
        """,
        re.VERBOSE
    )

    sources = (
        state.get("code_context", [])
        + state.get("rbac_files", [])
    )

    for item in sources:

        if not isinstance(item, dict):
            continue

        content = item.get("content", "")

        for method in method_pattern.findall(content):

            if method not in {
                "if",
                "for",
                "while",
                "switch",
                "catch",
                "function",
            }:

                known_methods.add(method)

    return known_methods


def collect_known_services(state):
    """
    Extract service class names from loaded source code.
    """

    known_services = set()

    service_pattern = re.compile(
        r"\bclass\s+([A-Za-z_$][A-Za-z0-9_$]*Service)\b"
    )

    sources = (
        state.get("code_context", [])
        + state.get("rbac_files", [])
    )

    for item in sources:

        if not isinstance(item, dict):
            continue

        content = item.get("content", "")

        known_services.update(
            service_pattern.findall(content)
        )

    return known_services


def extract_permission_calls(text):
    """
    Extract literal permissions from:

    permissionService.can('fullAccess')
    this.permissionService.can("contactAdd")
    """

    pattern = re.compile(
        r"""
        \bpermissionService
        \s*\.\s*
        can
        \s*\(
        \s*
        (['"])
        ([^'"]+)
        \1
        \s*\)
        """,
        re.VERBOSE
    )

    return [
        match.group(2)
        for match in pattern.finditer(text)
    ]


def extract_file_references(text):
    """
    Extract file references from generated text.
    """

    pattern = re.compile(
        r"""
        (?:
            [A-Za-z]:[\\/]
        )?
        (?:
            [\w.@-]+[\\/]
        )*
        [\w.-]+
        \.
        (?:ts|html|scss)
        \b
        """,
        re.VERBOSE
    )

    return sorted(
        set(pattern.findall(text))
    )


def extract_method_calls(text):
    """
    Extract calls using this.methodName().
    """

    pattern = re.compile(
        r"\bthis\.([A-Za-z_$][A-Za-z0-9_$]*)\s*\("
    )

    return sorted(
        set(pattern.findall(text))
    )


def extract_service_references(text):
    """
    Extract service class references.
    """

    pattern = re.compile(
        r"\b[A-Z][A-Za-z0-9_]*Service\b"
    )

    return sorted(
        set(pattern.findall(text))
    )


def file_exists_in_context(file_name, known_files):
    """
    Check whether a referenced file matches a known path.
    """

    normalized = normalize_path(file_name)

    return any(
        path == normalized
        or path.endswith("/" + normalized)
        for path in known_files
    )


def collect_rbac_content(state):
    """
    Collect the permissions.ts content.
    """

    content = []

    for item in state.get("rbac_files", []):

        if not isinstance(item, dict):
            continue

        file_name = normalize_path(
            item.get("file", "")
        )

        if file_name.endswith("/permissions.ts"):

            content.append(
                item.get("content", "")
            )

    return "\n".join(content)


# ============================================================
# Main Node
# ============================================================

def hallucination_checker(state):

    print("✅ Hallucination Checker Node")

        # ========================================================
    # Skip Validation When No Patch Exists
    # ========================================================

    patch_validation = state.get("patch_validation") or {}

    code_changes = str(
        state.get("code_changes", "") or ""
    )

    suggested_code = str(
        state.get("suggested_code", "") or ""
    )

    patch_suggestions = str(
        state.get("patch_suggestions", "") or ""
    )

    no_patch_statuses = {
        "NO_PATCH_REQUIRED",
        "REQUIRES_REVIEW",
        "NOT_APPLICABLE",
    }

    patch_status = str(
        patch_validation.get("status", "")
    ).upper()

    investigation_required = (
        "ADDITIONAL_INVESTIGATION_REQUIRED"
        in code_changes
        or "ADDITIONAL_INVESTIGATION_REQUIRED"
        in patch_suggestions
    )

    no_patch_available = (
        patch_status in no_patch_statuses
        and not patch_validation.get("verified_files")
    )

    if investigation_required or no_patch_available:

        print(
            "Skipping hallucination validation: "
            "No verified patch available."
        )

        validation = {
            "validation_status": "NOT_APPLICABLE",
            "valid_permissions": [],
            "invalid_permissions": [],
            "roles_used_as_permissions": [],
            "verified_files": [],
            "unverified_files": [],
            "verified_methods": [],
            "unverified_methods": [],
            "verified_services": [],
            "unverified_services": [],
            "already_implemented": [],
            "requires_investigation": investigation_required,
            "final_verdict": "NO_PATCH_TO_VALIDATE",
        }

        report = (
            "# Hallucination Validation\n\n"
            "## Deterministic Status\n\n"
            "NOT_APPLICABLE\n\n"
            "## Reason\n\n"
            "No verified code patch is available for validation.\n\n"
            "## Final Verdict\n\n"
            "NO_PATCH_TO_VALIDATE"
        )

        return {
            "hallucination_report": report,
            "hallucination_validation": validation,
        }

    # --------------------------------------------------------
    # 1. Read State
    # --------------------------------------------------------

    suggested_code = str(
        state.get("suggested_code", "") or ""
    )

    patch_suggestions = str(
        state.get("patch_suggestions", "") or ""
    )

    generated_code = "\n\n".join([
        suggested_code,
        patch_suggestions
    ])

    known_permissions = set(
        state.get("discovered_permissions", [])
    )

    known_roles = set(
        state.get("discovered_roles", [])
    )

    known_files = collect_known_files(state)

    known_methods = collect_known_methods(state)

    known_services = collect_known_services(state)

    # --------------------------------------------------------
    # 2. Validate Permissions
    # --------------------------------------------------------

    permission_calls = extract_permission_calls(
        generated_code
    )

    invalid_permissions = set()

    roles_used_as_permissions = set()

    valid_permissions = set()

    for permission in permission_calls:

        if permission in known_roles:

            roles_used_as_permissions.add(
                permission
            )

        elif permission not in known_permissions:

            invalid_permissions.add(
                permission
            )

        else:

            valid_permissions.add(
                permission
            )

    # --------------------------------------------------------
    # 3. Validate File References
    # --------------------------------------------------------

    file_references = extract_file_references(
        generated_code
    )

    verified_files = set()

    unverified_files = set()

    for file_name in file_references:

        if file_exists_in_context(
            file_name,
            known_files
        ):

            verified_files.add(file_name)

        else:

            unverified_files.add(file_name)

    # --------------------------------------------------------
    # 4. Validate Method References
    # --------------------------------------------------------

    method_calls = extract_method_calls(
        generated_code
    )

    verified_methods = set()

    unverified_methods = set()

    for method in method_calls:

        if method in known_methods:

            verified_methods.add(method)

        else:

            unverified_methods.add(method)

    # --------------------------------------------------------
    # 5. Validate Service References
    # --------------------------------------------------------

    service_references = extract_service_references(
        generated_code
    )

    verified_services = set()

    unverified_services = set()

    for service in service_references:

        if service in known_services:

            verified_services.add(service)

        else:

            unverified_services.add(service)

    # --------------------------------------------------------
    # 6. Detect Existing RBAC Functionality
    # --------------------------------------------------------

    rbac_content = collect_rbac_content(state)

    already_implemented = []

    if (
        "UserRole.ReadOnly" in generated_code
        and re.search(
            r"\bReadOnly\s*=",
            rbac_content
        )
    ):

        already_implemented.append(
            "ReadOnly role already exists"
        )

    if (
        "ROLE_MAPPING" in generated_code
        and "ROLE_MAPPING" in rbac_content
    ):

        already_implemented.append(
            "ROLE_MAPPING already exists"
        )

    if (
        "fullAccess" in generated_code
        and re.search(
            r"\bfullAccess\s*:",
            rbac_content
        )
    ):

        already_implemented.append(
            "fullAccess permission already exists"
        )

    # --------------------------------------------------------
    # 7. Determine Preliminary Validation Status
    # --------------------------------------------------------

    confirmed_invalid = bool(
        invalid_permissions
        or roles_used_as_permissions
    )

    requires_investigation = bool(
        unverified_files
        or unverified_methods
        or unverified_services
    )

    if confirmed_invalid:

        validation_status = "FAILED"

    elif requires_investigation:

        validation_status = "REQUIRES_REVIEW"

    else:

        validation_status = "PASSED"

    # --------------------------------------------------------
    # 8. Structured Validation Result
    # --------------------------------------------------------

    validation = {

        "validation_status": validation_status,

        "valid_permissions": sorted(
            valid_permissions
        ),

        "invalid_permissions": sorted(
            invalid_permissions
        ),

        "roles_used_as_permissions": sorted(
            roles_used_as_permissions
        ),

        "verified_files": sorted(
            verified_files
        ),

        "unverified_files": sorted(
            unverified_files
        ),

        "verified_methods": sorted(
            verified_methods
        ),

        "unverified_methods": sorted(
            unverified_methods
        ),

        "verified_services": sorted(
            verified_services
        ),

        "unverified_services": sorted(
            unverified_services
        ),

        "already_implemented": already_implemented,

        "requires_investigation": (
            confirmed_invalid
            or requires_investigation
        ),
    }

    # --------------------------------------------------------
    # 9. LLM Review
    # --------------------------------------------------------

    prompt = f"""
You are a Senior Angular Architect and Code Reviewer.

Review generated code and patch suggestions.

==================================================
JIRA REQUIREMENT
==================================================

Summary:

{state.get("jira_summary", "")}

Description:

{state.get("jira_description", "")}

==================================================
DETERMINISTIC VALIDATION
==================================================

{validation}

==================================================
KNOWN PERMISSIONS
==================================================

{sorted(known_permissions)}

==================================================
KNOWN ROLES
==================================================

{sorted(known_roles)}

==================================================
KNOWN METHODS
==================================================

{sorted(known_methods)}

==================================================
KNOWN SERVICES
==================================================

{sorted(known_services)}

==================================================
GENERATED CODE
==================================================

{generated_code}

==================================================
SOURCE CODE
==================================================

{state.get("code_context", [])}

==================================================
CRITICAL VALIDATION RULES
==================================================

The deterministic validation results must not be ignored.

Distinguish these categories:

1. VERIFIED

The reference exists in supplied source code.

2. CONFIRMED_INVALID

The reference violates a known definition.

Examples:

permissionService.can('ReadOnly')

permissionService.can('Admin')

3. UNVERIFIED

The reference cannot be confirmed from loaded source.

Do not automatically classify it as invalid.

4. PROPOSED_NEW

A method, file, or service explicitly proposed as new.

Do not claim that proposed new code already exists.

==================================================
METHOD VALIDATION
==================================================

Do not claim methods exist unless source evidence
supports their existence.

If a method is not found in loaded source code:

Mark it UNVERIFIED.

If it is clearly proposed as new:

Mark it PROPOSED_NEW.

Do not invent supporting evidence.

==================================================
ROOT CAUSE RULES
==================================================

Do not assume:

- Historical logging is missing
- History retrieval is missing
- API mapping is missing
- UI rendering is missing

merely because a Jira defect is reproduced.

If evidence is insufficient:

Recommend additional investigation.

==================================================
FINAL VERDICT RULES
==================================================

If deterministic validation_status is FAILED:

Final verdict must be UNSAFE.

If deterministic validation_status is REQUIRES_REVIEW:

Final verdict cannot be SAFE without further verification.

If deterministic validation_status is PASSED:

The result may be SAFE only if no additional
unsupported claims are identified.

==================================================
OUTPUT FORMAT
==================================================

# Hallucination Review

# Deterministic Validation Status

# Verified References

# Confirmed Invalid References

# Unverified References

# Proposed New References

# Already Implemented

# Unsupported Claims

# Recommended Investigation

# Final Verdict

Choose exactly one:

SAFE
PARTIALLY_SAFE
UNSAFE
"""

    response = llm.invoke(prompt)

    llm_report = str(
        response.content or ""
    )

    # --------------------------------------------------------
    # 10. Enforce Final Verdict
    # --------------------------------------------------------

    if validation_status == "FAILED":

        final_verdict = "UNSAFE"

    elif validation_status == "REQUIRES_REVIEW":

        final_verdict = "PARTIALLY_SAFE"

    else:

        # Do not automatically trust an LLM SAFE verdict.
        # Retain a conservative result if the review flags
        # unsupported references.

        if re.search(
            r"(?im)^\s*UNSAFE\s*$",
            llm_report
        ):

            final_verdict = "UNSAFE"

        elif re.search(
            r"(?im)^\s*PARTIALLY_SAFE\s*$",
            llm_report
        ):

            final_verdict = "PARTIALLY_SAFE"

        else:

            final_verdict = "SAFE"

    validation["final_verdict"] = final_verdict

    # --------------------------------------------------------
    # 11. Build Final Report
    # --------------------------------------------------------

    report = f"""
# Hallucination Validation

## Deterministic Status

{validation_status}

## Invalid Permissions

{validation["invalid_permissions"]}

## Roles Used As Permissions

{validation["roles_used_as_permissions"]}

## Unverified Files

{validation["unverified_files"]}

## Unverified Methods

{validation["unverified_methods"]}

## Unverified Services

{validation["unverified_services"]}

## Already Implemented

{validation["already_implemented"]}

## LLM Review

{llm_report}

## Final Verdict

{final_verdict}
"""

    print(
        "Hallucination Validation:",
        validation_status
    )

    print(
        "Final Verdict:",
        final_verdict
    )

    # --------------------------------------------------------
    # 12. Return LangGraph State Updates
    # --------------------------------------------------------

    return {
        "hallucination_report": report,
        "hallucination_validation": validation,
    }