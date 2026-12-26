import ast
import json
import re


# ============================================================
# Configuration
# ============================================================

MAX_EVIDENCE_ITEMS = 100

CONTEXT_LINES = 2

MAX_CONTEXT_CHARACTERS = 1200

GENERIC_TERMS = {
    "view",
    "page",
    "screen",
    "component",
    "details",
    "button",
    "table",
    "list",
    "form",
    "dialog",
    "service",
    "data",
    "issue",
    "change",
    "update",
    "implement",
    "implementation",
    "the",
    "and",
    "for",
    "with",
    "from",
    "that",
    "this",
    "when",
    "after",
    "before",
}


# ============================================================
# Technical Evidence Patterns
# ============================================================

TECHNICAL_PATTERNS = {
    "permission_check": [
        "permissionservice.can",
        "permissionservice.getpermission",
    ],

    "role_mapping": [
        "role_mapping",
        "userrole.",
        "permissions.readonly",
    ],

    "history": [
        "history",
        "historical",
        "historyflag",
        "ishistorymode",
    ],

    "deletion": [
        "isdeleted",
        "delete",
        "ondelete",
        "deletedate",
    ],

    "api": [
        "httpclient",
        "this.http.",
        ".get(",
        ".post(",
        ".patch(",
        ".delete(",
    ],

    "mapping": [
        "map(",
        "mapper",
        "mapping",
        "columnref",
        "cellvalue",
        "textcolumn(",
    ],

    "rendering": [
        "@if",
        "@for",
        "*ngif",
        "*ngfor",
        "[value]",
        "[disabled]",
        "mat-table",
    ],

    "state": [
        "selector",
        "select(",
        "store.select",
        "ngrx",
    ],
}


# ============================================================
# Helper Functions
# ============================================================

def normalize_text(value):
    return str(value).lower().strip()


def split_identifier(value):
    """
    Split camelCase, PascalCase, underscores,
    and hyphenated identifiers.

    Example:
        householdIncomeGroupUpdatedDate

    Becomes:
        household income group updated date
    """

    text = str(value)

    text = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1 \2",
        text
    )

    text = re.sub(
        r"([A-Z])([A-Z][a-z])",
        r"\1 \2",
        text
    )

    return [
        token.lower()
        for token in re.findall(
            r"[A-Za-z0-9]+",
            text
        )
    ]


def keyword_matches(keyword, text):
    """
    Match keywords against source code.

    Supports:
    - Exact identifiers
    - camelCase
    - PascalCase
    - Multiword business terms
    """

    keyword = normalize_text(keyword)

    if not keyword:
        return False

    text_lower = normalize_text(text)

    # Exact identifier or substring match.
    if keyword in text_lower:
        return True

    keyword_tokens = split_identifier(keyword)
    text_tokens = split_identifier(text)

    if not keyword_tokens:
        return False

    size = len(keyword_tokens)

    for index in range(
        len(text_tokens) - size + 1
    ):

        if (
            text_tokens[index:index + size]
            == keyword_tokens
        ):
            return True

    return False


def parse_keywords(value):
    """
    Parse keywords from LangGraph state.

    Supports:
    - Python lists
    - JSON lists
    - Markdown-wrapped lists
    """

    if isinstance(value, list):
        parsed = value

    elif isinstance(value, str):

        text = value.strip()

        text = re.sub(
            r"^```(?:json|python)?\s*",
            "",
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"\s*```$",
            "",
            text
        )

        try:
            parsed = json.loads(text)

        except (json.JSONDecodeError, ValueError):

            try:
                parsed = ast.literal_eval(text)

            except (SyntaxError, ValueError):
                parsed = []

    else:
        parsed = []

    if not isinstance(parsed, list):
        return []

    result = []
    seen = set()

    for item in parsed:

        if not isinstance(item, str):
            continue

        term = item.strip()

        normalized = term.lower()

        if not normalized:
            continue

        if normalized in GENERIC_TERMS:
            continue

        if normalized in seen:
            continue

        seen.add(normalized)
        result.append(term)

    return result


def extract_summary_terms(summary):
    """
    Extract useful business terms from Jira summary.
    """

    if not isinstance(summary, str):
        return []

    words = re.findall(
        r"[A-Za-z][A-Za-z0-9_]*",
        summary
    )

    result = []
    seen = set()

    for word in words:

        normalized = word.lower()

        if len(normalized) < 3:
            continue

        if normalized in GENERIC_TERMS:
            continue

        if normalized in seen:
            continue

        seen.add(normalized)
        result.append(word)

    return result


def collect_ticket_terms(state):
    """
    Collect relevant search terms for the current ticket.
    """

    keywords = parse_keywords(
        state.get("keywords", [])
    )

    summary_terms = extract_summary_terms(
        state.get("jira_summary", "")
    )

    result = []
    seen = set()

    for term in keywords + summary_terms:

        normalized = term.lower()

        if normalized in seen:
            continue

        seen.add(normalized)
        result.append(term)

    return result


def detect_evidence_types(line):
    """
    Identify technical concepts present in a source line.
    """

    text = normalize_text(line)

    evidence_types = []

    for category, patterns in TECHNICAL_PATTERNS.items():

        if any(
            pattern in text
            for pattern in patterns
        ):

            evidence_types.append(category)

    return evidence_types


def calculate_evidence_score(
    matched_terms,
    evidence_types,
    file_path
):
    """
    Calculate relevance score.

    Business terms have greater weight
    than generic technical patterns.
    """

    score = 0

    # Business keyword matches.
    score += len(matched_terms) * 40

    # Multiple relevant terms.
    if len(matched_terms) >= 2:
        score += 60

    if len(matched_terms) >= 3:
        score += 40

    # Technical evidence.
    score += len(evidence_types) * 15

    # Relevant source files.
    normalized_path = file_path.replace(
        "\\",
        "/"
    ).lower()

    if "/features/" in normalized_path:
        score += 15

    if ".component." in normalized_path:
        score += 10

    if ".service." in normalized_path:
        score += 10

    return score


def get_context(
    lines,
    line_index
):
    """
    Return nearby source lines.

    line_index is zero-based.
    """

    start = max(
        0,
        line_index - CONTEXT_LINES
    )

    end = min(
        len(lines),
        line_index + CONTEXT_LINES + 1
    )

    context = []

    for index in range(start, end):

        context.append(
            f"{index + 1}: {lines[index]}"
        )

    result = "\n".join(context)

    return result[
        :MAX_CONTEXT_CHARACTERS
    ]


def is_readonly_evidence(item):
    """
    Identify RBAC / ReadOnly evidence.

    Preserves compatibility with downstream nodes.
    """

    text = normalize_text(
        item.get("evidence", "")
    )

    return any(
        pattern in text
        for pattern in [
            "readonly",
            "fullaccess",
            "permissionservice.can",
            "role_mapping",
            "userrole.",
        ]
    )


# ============================================================
# Main LangGraph Node
# ============================================================

def evidence_extractor(state):

    print("✅ Evidence Extractor Node")

    ticket_terms = collect_ticket_terms(
        state
    )

    print(
        "Evidence Search Terms:",
        ticket_terms
    )

    evidence = []

    seen = set()

    # --------------------------------------------------------
    # 1. Process Source Files
    # --------------------------------------------------------

    for file in state.get(
        "code_context",
        []
    ):

        if not isinstance(file, dict):
            continue

        content = file.get(
            "content",
            ""
        )

        file_name = file.get(
            "file",
            ""
        )

        if not isinstance(content, str):
            continue

        if not content.strip():
            continue

        lines = content.splitlines()

        # ----------------------------------------------------
        # 2. Analyze Each Line
        # ----------------------------------------------------

        for line_index, line in enumerate(
            lines
        ):

            line_text = line.strip()

            if not line_text:
                continue

            matched_terms = [
                term
                for term in ticket_terms
                if keyword_matches(
                    term,
                    line_text
                )
            ]

            evidence_types = detect_evidence_types(
                line_text
            )

            # Require ticket relevance.
            #
            # Technical patterns alone are not enough
            # to classify unrelated code as evidence.

            if not matched_terms:
                continue

            # ------------------------------------------------
            # 3. Score Evidence
            # ------------------------------------------------

            score = calculate_evidence_score(
                matched_terms=matched_terms,
                evidence_types=evidence_types,
                file_path=file_name
            )

            # ------------------------------------------------
            # 4. Deduplicate
            # ------------------------------------------------

            key = (
                file_name.lower(),
                line_index + 1
            )

            if key in seen:
                continue

            seen.add(key)

            # ------------------------------------------------
            # 5. Collect Evidence
            # ------------------------------------------------

            evidence.append({
                "file": file_name,
                "line": line_index + 1,
                "evidence": line_text,
                "matched_terms": matched_terms,
                "evidence_types": evidence_types,
                "score": score,
                "context": get_context(
                    lines,
                    line_index
                ),
            })

    # --------------------------------------------------------
    # 6. Sort Evidence
    # --------------------------------------------------------

    evidence.sort(
        key=lambda item: (
            item["score"],
            len(item["matched_terms"]),
        ),
        reverse=True
    )

    # --------------------------------------------------------
    # 7. Limit Evidence
    # --------------------------------------------------------

    unique_evidence = evidence[
        :MAX_EVIDENCE_ITEMS
    ]

    # --------------------------------------------------------
    # 8. ReadOnly Evidence
    # --------------------------------------------------------

    readonly_evidence = [
        item
        for item in unique_evidence
        if is_readonly_evidence(item)
    ]

    # --------------------------------------------------------
    # 9. Logging
    # --------------------------------------------------------

    print(
        f"Found {len(evidence)} matching evidence items"
    )

    print(
        f"Returning {len(unique_evidence)} evidence items"
    )

    print(
        f"ReadOnly evidence items: "
        f"{len(readonly_evidence)}"
    )

    print("\n=== TOP EVIDENCE ===")

    for item in unique_evidence[:10]:

        print(
            f"{item['score']:4} | "
            f"{item['file']} | "
            f"Line {item['line']} | "
            f"{item['matched_terms']}"
        )

    # --------------------------------------------------------
    # 10. Return State Update
    # --------------------------------------------------------

    return {
        "evidence_list": unique_evidence,
        "readonly_evidence": readonly_evidence,
    }