import ast
import json
import os
import re

from pathlib import Path

from tools.code_search_tool import (
    search_code,
    normalize_keywords,
    keyword_matches,
)


# ============================================================
# Configuration
# ============================================================

DEFAULT_PROJECT_PATH = (
    r"C:\Users\X489593\projects"
    r"\oml-mfs-mdm-mastering-dmp-service\src"
)

MAX_IMPACTED_FILES = 15

MAX_SEARCH_RESULTS = 200


GENERIC_WORDS = {
    "implement",
    "implementation",
    "implemented",
    "issue",
    "ticket",
    "bug",
    "fix",
    "fixed",
    "change",
    "changes",
    "the",
    "and",
    "for",
    "with",
    "from",
    "that",
    "this",
    "have",
    "has",
    "does",
    "not",
    "when",
    "after",
    "before",
    "under",
    "into",
    "screen",
    "page",
    "component",
    "service",
    "details",
}


# ============================================================
# Helper Functions
# ============================================================

def parse_keywords(value):
    """
    Parse keywords returned by the LLM.

    Supports:
    - Python list
    - JSON list
    - Markdown-wrapped list
    - Already parsed list

    Returns normalized keywords.
    """

    if isinstance(value, list):
        return normalize_keywords(value)

    if not isinstance(value, str):
        return []

    text = value.strip()

    if not text:
        return []

    # --------------------------------------------------------
    # Remove Markdown Code Fences
    # --------------------------------------------------------

    text = re.sub(
        r"^```(?:json|python)?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"\s*```$",
        "",
        text,
    )

    # --------------------------------------------------------
    # Parse JSON or Python List
    # --------------------------------------------------------

    try:
        parsed = json.loads(text)

    except (json.JSONDecodeError, ValueError):

        try:
            parsed = ast.literal_eval(text)

        except (SyntaxError, ValueError):
            return []

    if not isinstance(parsed, list):
        return []

    return normalize_keywords(parsed)


def extract_summary_terms(summary):
    """
    Extract meaningful terms from the Jira summary.

    Preserve domain-specific identifiers
    and business terms.
    """

    if not isinstance(summary, str):
        return []

    words = re.findall(
        r"[A-Za-z][A-Za-z0-9_]*",
        summary
    )

    terms = []
    seen = set()

    for word in words:

        normalized = word.lower().strip()

        if len(normalized) < 3:
            continue

        if normalized in GENERIC_WORDS:
            continue

        if normalized in seen:
            continue

        seen.add(normalized)
        terms.append(normalized)

    return terms


def merge_search_terms(*groups):
    """
    Combine search terms while preserving order.

    Remove duplicates without changing
    the original keyword priority.
    """

    result = []
    seen = set()

    for group in groups:

        if not isinstance(group, (list, tuple, set)):
            continue

        for term in group:

            if not isinstance(term, str):
                continue

            normalized = term.lower().strip()

            if not normalized:
                continue

            if normalized in seen:
                continue

            seen.add(normalized)
            result.append(normalized)

    return result


def normalize_file_path(path):
    """
    Normalize Windows and Unix file paths.

    Used for grouping files consistently.
    """

    return str(path).replace("\\", "/").lower()


def calculate_file_score(
    file_path,
    matches,
    search_terms
):
    """
    Calculate file-level relevance.

    Uses:
    - Best line score
    - Number of matching lines
    - Number of distinct keywords
    - Filename relevance

    No hardcoded business-feature boosts.

    Preserves existing scoring weights.
    """

    if not matches:
        return 0

    filename = Path(file_path).name

    # --------------------------------------------------------
    # 1. Best Line Score
    # --------------------------------------------------------

    best_line_score = max(
        item.get("score", 0)
        for item in matches
    )

    matched_terms = set()

    # --------------------------------------------------------
    # 2. Distinct Keyword Matches
    # --------------------------------------------------------

    for item in matches:

        keyword_text = item.get(
            "keyword",
            ""
        )

        for term in keyword_text.split(","):

            term = term.strip().lower()

            if term:
                matched_terms.add(term)

    score = best_line_score

    # Reward different matching keywords.
    score += len(matched_terms) * 40

    # --------------------------------------------------------
    # 3. Multiple Relevant Lines
    # --------------------------------------------------------

    score += min(
        len(matches),
        5
    ) * 10

    # --------------------------------------------------------
    # 4. Filename Relevance
    # --------------------------------------------------------

    filename_matches = sum(
        1
        for term in search_terms
        if keyword_matches(
            term,
            filename
        )
    )

    score += filename_matches * 60

    return score


# ============================================================
# Main LangGraph Node
# ============================================================

def search_project(state):
    """
    Search the Angular source repository using Jira
    ticket keywords and summary terms.

    Workflow:
    1. Parse extracted keywords.
    2. Extract Jira summary terms.
    3. Merge search terms.
    4. Resolve Angular project path.
    5. Search source code.
    6. Group matches by file.
    7. Calculate file-level relevance.
    8. Rank impacted files.
    9. Return the top impacted files.

    Preserves the existing LangGraph state contract:

        {
            "impacted_files": [...]
        }

    Compatible with:

        from graph.nodes.search_code import search_project
    """

    print("✅ Search Code Node")

    # ========================================================
    # 1. Extract LLM Keywords
    # ========================================================

    keyword_text = state.get(
        "keywords",
        "[]"
    )

    keywords = parse_keywords(
        keyword_text
    )

    # ========================================================
    # 2. Extract Jira Summary Terms
    # ========================================================

    jira_summary = state.get(
        "jira_summary",
        ""
    )

    summary_terms = extract_summary_terms(
        jira_summary
    )

    # ========================================================
    # 3. Combine Search Terms
    # ========================================================

    search_terms = merge_search_terms(
        keywords,
        summary_terms
    )

    print(
        "Search Terms:",
        search_terms
    )

    if not search_terms:

        print(
            "No meaningful search terms found."
        )

        return {
            "impacted_files": []
        }

    # ========================================================
    # 4. Resolve Project Path
    # ========================================================

    project_path = (
        state.get("project_path")
        or os.getenv("ANGULAR_PROJECT_PATH")
        or DEFAULT_PROJECT_PATH
    )

    project_root = Path(
        project_path
    )

    if not project_root.exists():

        print(
            "Project path does not exist:",
            project_root
        )

        return {
            "impacted_files": []
        }

    if not project_root.is_dir():

        print(
            "Project path is not a directory:",
            project_root
        )

        return {
            "impacted_files": []
        }

    print(
        "Searching Project:",
        project_root
    )

    print(
        "Code Search Keywords:",
        search_terms
    )

    # ========================================================
    # 5. Search Source Code
    # ========================================================

    matches = search_code(
        keywords=search_terms,
        project_path=str(project_root),
        max_results=MAX_SEARCH_RESULTS
    )

    print(
        f"Search returned {len(matches)} line matches"
    )

    if not matches:

        print(
            "No matching source code found."
        )

        return {
            "impacted_files": []
        }

    # ========================================================
    # 6. Group Matches by File
    # ========================================================

    grouped_files = {}

    for item in matches:

        if not isinstance(item, dict):
            continue

        file_path = item.get(
            "file",
            ""
        )

        if not file_path:
            continue

        normalized_path = normalize_file_path(
            file_path
        )

        if normalized_path not in grouped_files:

            grouped_files[normalized_path] = {
                "file": file_path,
                "matches": []
            }

        grouped_files[
            normalized_path
        ]["matches"].append(item)

    # ========================================================
    # 7. Calculate File-Level Scores
    # ========================================================

    ranked_files = []

    for file_data in grouped_files.values():

        file_path = file_data["file"]

        file_matches = file_data["matches"]

        if not file_matches:
            continue

        score = calculate_file_score(
            file_path=file_path,
            matches=file_matches,
            search_terms=search_terms
        )

        # Preserve the strongest matching line.
        best_match = max(
            file_matches,
            key=lambda item: item.get(
                "score",
                0
            )
        )

        # Preserve the existing impacted_files format
        # for classify_files and read_source.

        ranked_files.append({
            "file": file_path,

            "line_number": best_match.get(
                "line_number",
                0
            ),

            "keyword": best_match.get(
                "keyword",
                ""
            ),

            "score": score,

            "code": best_match.get(
                "code",
                ""
            ),

            "is_evidence": any(
                item.get(
                    "is_evidence",
                    False
                )
                for item in file_matches
            ),

            "match_count": len(
                file_matches
            ),
        })

    # ========================================================
    # 8. Sort Files by Relevance
    # ========================================================

    ranked_files.sort(
        key=lambda item: (
            -item["score"],
            normalize_file_path(
                item["file"]
            )
        )
    )

    # ========================================================
    # 9. Select Top Impacted Files
    # ========================================================

    impacted_files = ranked_files[
        :MAX_IMPACTED_FILES
    ]

    # ========================================================
    # 10. Debug Logging
    # ========================================================

    print(
        "\n=== TOP SEARCH RESULTS ==="
    )

    for item in ranked_files[:20]:

        print(
            f"{item['score']:4} | "
            f"{item['match_count']:2} matches | "
            f"{Path(item['file']).name}"
        )

    print(
        "\n=== IMPACTED FILES ==="
    )

    for index, item in enumerate(
        impacted_files,
        start=1
    ):

        print(
            f"{index:2}. "
            f"{item['file']}"
        )

    print(
        f"\nTotal impacted files: "
        f"{len(impacted_files)}"
    )

    # ========================================================
    # 11. Return LangGraph State Update
    # ========================================================

    return {
        "impacted_files": impacted_files
    }