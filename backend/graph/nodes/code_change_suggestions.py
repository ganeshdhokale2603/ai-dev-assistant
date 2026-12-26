"""Evidence-grounded code-change suggestion node for LangGraph."""
import json
import re
from agents.llm import llm

MAX_SOURCE_FILES = 15
MAX_SOURCE_CHARACTERS = 12000
MAX_EVIDENCE_ITEMS = 60
VALID_SUGGESTION_STATUSES = {
    "PROPOSED", "NO_CHANGES_REQUIRED", "ADDITIONAL_INVESTIGATION_REQUIRED"
}


def parse_json_response(content):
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
        value = json.loads(text)
        return value if isinstance(value, dict) else {}
    except (json.JSONDecodeError, TypeError):
        return {}


def normalize_path(path):
    return str(path).replace("\\", "/").lower().strip()


def normalize_suggestion_status(value):
    status = str(value).strip().upper()
    return status if status in VALID_SUGGESTION_STATUSES else "ADDITIONAL_INVESTIGATION_REQUIRED"


def extract_implementation_status(text):
    """Read the explicit Markdown Status section, not incidental mentions."""
    if not isinstance(text, str):
        return "UNKNOWN"
    match = re.search(
        r"(?im)^\s*(?:#{1,6}\s*)?Status\s*:?\s*\n+\s*"
        r"(Already Implemented|Partially Implemented|Not Implemented|Implemented|Unknown)\b",
        text,
    )
    if not match:
        return "UNKNOWN"
    status = match.group(1).upper().replace(" ", "_")
    return "IMPLEMENTED" if status == "ALREADY_IMPLEMENTED" else status


def get_known_files(code_context):
    known_files = {}
    for item in code_context or []:
        if not isinstance(item, dict):
            continue
        file_path = item.get("file", "")
        content = item.get("content", "")
        if not file_path or not isinstance(content, str):
            continue
        known_files[normalize_path(file_path)] = {
            "file": file_path,
            "content": content,
            "truncated": bool(item.get("truncated", False)),
        }
    return known_files


def resolve_known_file(file_path, known_files):
    normalized = normalize_path(file_path)
    if not normalized:
        return None
    if normalized in known_files:
        return known_files[normalized]
    matches = [
        data for path, data in known_files.items()
        if path.endswith("/" + normalized)
    ]
    return matches[0] if len(matches) == 1 else None


def format_source_context(code_context):
    sections = []
    for item in (code_context or [])[:MAX_SOURCE_FILES]:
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
            f"FILE: {item.get('file', '')}\nTRUNCATED: {truncated}\nSOURCE CODE:\n{content}"
        )
    return "\n\n".join(sections)


def format_evidence(evidence_list):
    formatted = []
    for item in (evidence_list or [])[:MAX_EVIDENCE_ITEMS]:
        if not isinstance(item, dict):
            continue
        formatted.append({
            "file": item.get("file", ""),
            "line": item.get("line", 0),
            "evidence": item.get("evidence", ""),
            "context": item.get("context", ""),
        })
    return json.dumps(formatted, ensure_ascii=False, indent=2)


def build_report(status, reason, suggestions, requires_verification):
    lines = [
        "# Code Change Suggestions", "", f"Status: {status}", "",
        "# Reason", "", reason or "No reason provided.", "",
    ]
    if suggestions:
        lines.extend(["# Verified Target Files and Proposed Changes", ""])
        for index, suggestion in enumerate(suggestions, start=1):
            lines.extend([
                f"## Suggestion {index}", "", f"File: {suggestion['file']}", "",
                "Existing Code:", "", "```typescript", suggestion["existing_code"], "```", "",
                "Proposed Change:", "", suggestion["action"], "",
                "Reason:", "", suggestion["reason"], "",
                "Supporting Evidence:", "", suggestion["evidence"], "",
                "Tests Required:", "",
            ])
            tests = suggestion.get("tests_required", [])
            lines.extend([f"- {test}" for test in tests] if tests else ["Not specified."])
            lines.append("")
    else:
        lines.extend(["# Proposed Changes", "", "None.", ""])
    lines.extend(["# Requires Verification", ""])
    lines.extend([f"- {item}" for item in requires_verification] if requires_verification else ["None."])
    return "\n".join(lines)


def code_change_suggestions(state):
    print("Code Change Suggestions Node")
    implementation_status = state.get("implementation_status", "")
    gap_analysis = state.get("gap_analysis", "")
    status = extract_implementation_status(gap_analysis)
    if status == "UNKNOWN":
        status = extract_implementation_status(implementation_status)
    print("Implementation Status:", status)

    if status == "IMPLEMENTED":
        return {"code_changes": build_report(
            "NO_CHANGES_REQUIRED",
            "The current assessment indicates that the requested functionality exists.",
            [], ["Complete QA validation and investigate any reproduced defects."],
        )}
    if status == "UNKNOWN":
        return {"code_changes": build_report(
            "ADDITIONAL_INVESTIGATION_REQUIRED",
            "Available evidence does not establish a confirmed implementation gap.",
            [], ["Verify the Jira reproduction steps and API response.",
                 "Inspect additional relevant source-code dependencies."],
        )}

    code_context = state.get("code_context", [])
    known_files = get_known_files(code_context)
    if not known_files:
        return {"code_changes": build_report(
            "ADDITIONAL_INVESTIGATION_REQUIRED", "No source files were loaded.",
            [], ["Load relevant source files before proposing changes."],
        )}

    prompt = f"""You are a Senior Angular Architect and Code Reviewer.
Generate code-change suggestions ONLY for confirmed missing requirements.

JIRA SUMMARY:
{state.get('jira_summary', '')}

JIRA DESCRIPTION:
{state.get('jira_description', '')}

REQUIREMENT ANALYSIS:
{state.get('summary', '')}

IMPLEMENTATION STATUS:
{implementation_status}

GAP ANALYSIS:
{gap_analysis}

ROOT CAUSE ANALYSIS:
{state.get('root_cause_analysis', '')}

JIRA COMMENT ANALYSIS:
{state.get('jira_comment_analysis', '')}

DISCOVERED PERMISSIONS:
{state.get('discovered_permissions', [])}

SOURCE CODE:
{format_source_context(code_context)}

TICKET-SPECIFIC EVIDENCE:
{format_evidence(state.get('evidence_list', []))}

RULES:
1. Suggest changes only for CONFIRMED_MISSING functionality with source evidence.
2. A reproduced defect is not proof of missing implementation.
3. Do not invent files, methods, services, APIs, permissions, or selectors.
4. Use only files in SOURCE CODE and copy existing_code exactly.
5. Do not recommend functionality already present.
6. Do not generate placeholder code or replace entire components unnecessarily.
7. If root cause or source evidence is uncertain, request investigation.
8. For history tickets, do not assume logging or retrieval is missing.
9. Attribute-level deletion may intentionally set current values to null;
   previous historical values may still need to remain visible.
10. Never recommend filtering null historical records or blocking intentional null deletion.
11. Do not recommend adding a field already in history-table configuration.
12. Only use discovered permission names when suggesting RBAC changes.

Return ONLY valid JSON, no Markdown or code fences:
{{
  "status": "ADDITIONAL_INVESTIGATION_REQUIRED",
  "reason": "",
  "suggestions": [
    {{
      "file": "",
      "existing_code": "",
      "action": "",
      "reason": "",
      "evidence": "",
      "tests_required": []
    }}
  ],
  "requires_verification": []
}}
Allowed statuses: PROPOSED, NO_CHANGES_REQUIRED, ADDITIONAL_INVESTIGATION_REQUIRED.
Use an empty suggestions array when no confirmed gap is established.
"""

    response = llm.invoke(prompt)
    parsed = parse_json_response(str(response.content))
    if not parsed:
        return {"code_changes": build_report(
            "ADDITIONAL_INVESTIGATION_REQUIRED", "The LLM response could not be parsed.",
            [], ["Review the generated analysis and verify source-code evidence."],
        )}

    response_status = normalize_suggestion_status(parsed.get("status", ""))
    reason = str(parsed.get("reason", "")).strip()
    raw_verification = parsed.get("requires_verification", [])
    requires_verification = [item for item in raw_verification if isinstance(item, str)] if isinstance(raw_verification, list) else []
    suggestions = parsed.get("suggestions", [])
    if not isinstance(suggestions, list):
        suggestions = []

    verified_suggestions = []
    rejected_suggestions = []
    for suggestion in suggestions:
        if not isinstance(suggestion, dict):
            continue
        file_path = suggestion.get("file", "")
        existing_code = suggestion.get("existing_code", "")
        action = suggestion.get("action", "")
        suggestion_reason = suggestion.get("reason", "")
        supporting_evidence = suggestion.get("evidence", "")
        known_file = resolve_known_file(file_path, known_files)
        if not known_file:
            rejected_suggestions.append(f"Unverified file: {file_path}")
            continue
        if not isinstance(existing_code, str) or not existing_code.strip() or existing_code not in known_file["content"]:
            rejected_suggestions.append(f"Existing code not verified: {file_path}")
            continue
        if any(not isinstance(value, str) or not value.strip() for value in (action, suggestion_reason, supporting_evidence)):
            rejected_suggestions.append(f"Incomplete recommendation: {file_path}")
            continue
        lower_action = action.lower()
        unsafe_patterns = (
            "filter out records with null", "filter out null records",
            "prevent null values from being submitted", "block null submissions",
            "exclude deleted records from history",
        )
        if any(pattern in lower_action for pattern in unsafe_patterns):
            rejected_suggestions.append(f"Potentially unsafe recommendation: {file_path}")
            continue
        tests_required = suggestion.get("tests_required", [])
        if not isinstance(tests_required, list):
            tests_required = []
        verified_suggestions.append({
            "file": known_file["file"], "existing_code": existing_code,
            "action": action, "reason": suggestion_reason,
            "evidence": supporting_evidence, "tests_required": tests_required,
        })

    requires_verification.extend(rejected_suggestions)
    if verified_suggestions:
        final_status = "PROPOSED"
    elif response_status == "NO_CHANGES_REQUIRED" and not rejected_suggestions:
        final_status = "NO_CHANGES_REQUIRED"
    else:
        final_status = "ADDITIONAL_INVESTIGATION_REQUIRED"

    print("Code Suggestions Status:", final_status)
    print("Verified Target Suggestions:", len(verified_suggestions))
    print("Rejected Suggestions:", len(rejected_suggestions))
    return {"code_changes": build_report(
        final_status, reason, verified_suggestions, requires_verification,
    )}
