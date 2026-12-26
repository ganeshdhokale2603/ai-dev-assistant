import re
from pathlib import Path


# ============================================================
# Configuration
# ============================================================

EXCLUDED_DIRS = {
    "node_modules",
    ".git",
    "dist",
    ".angular",
    "coverage",
    ".venv",
    "build",
}

EXCLUDED_FILES = {
    "styles.scss",
    "theme.scss",
    "main.server.ts",
    "polyfills.ts",
}

ALLOWED_EXTENSIONS = {
    ".ts",
    ".html",
    ".scss",
}

GENERIC_KEYWORDS = {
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
}


# ============================================================
# Helper Functions
# ============================================================

def normalize_text(value):
    """
    Normalize text for consistent matching.
    """

    return str(value).lower().strip()


def normalize_keywords(keywords):
    """
    Remove duplicates and low-value generic keywords.

    Preserve meaningful business terms.
    """

    if not isinstance(keywords, (list, tuple, set)):
        return []

    result = []
    seen = set()

    for keyword in keywords:

        if not isinstance(keyword, str):
            continue

        keyword = normalize_text(keyword)

        if not keyword:
            continue

        if keyword in GENERIC_KEYWORDS:
            continue

        if keyword in seen:
            continue

        seen.add(keyword)
        result.append(keyword)

    return result


def tokenize(value):
    """
    Split paths and identifiers into searchable terms.

    Examples:
        householdIncomeUpdatedDate
        -> household income updated date

        history-details.component.ts
        -> history details component ts
    """

    text = str(value)

    # Split camelCase and PascalCase.
    text = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1 \2",
        text
    )

    # Split acronym boundaries.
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
    Match business terms using token boundaries.

    Supports:
    - Exact identifiers
    - CamelCase identifiers
    - Hyphenated filenames
    - Multiword business terms
    """

    keyword = normalize_text(keyword)

    if not keyword:
        return False

    text_lower = normalize_text(text)

    # Exact identifier match.
    if keyword in text_lower:
        return True

    keyword_tokens = tokenize(keyword)
    text_tokens = tokenize(text)

    if not keyword_tokens:
        return False

    # Match contiguous token sequences.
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


def calculate_score(
    file_path,
    line,
    matched_keywords,
    all_keywords
):
    """
    Calculate relevance using ticket-specific keywords.

    No hardcoded boosts for Preferences, RBAC,
    History, or any other business feature.
    """

    path = Path(file_path)

    filename = path.name
    filepath = str(path).replace("\\", "/").lower()

    score = 0

    # --------------------------------------------------------
    # 1. Keyword Matches
    # --------------------------------------------------------

    score += len(matched_keywords) * 25

    # Multiple business terms on the same line.
    if len(matched_keywords) >= 2:
        score += 75

    if len(matched_keywords) >= 3:
        score += 50

    # --------------------------------------------------------
    # 2. Filename Relevance
    # --------------------------------------------------------

    filename_matches = [
        keyword
        for keyword in all_keywords
        if keyword_matches(
            keyword,
            filename
        )
    ]

    score += len(filename_matches) * 100

    # --------------------------------------------------------
    # 3. Directory Relevance
    # --------------------------------------------------------

    directory_matches = [
        keyword
        for keyword in all_keywords
        if keyword_matches(
            keyword,
            str(path.parent)
        )
    ]

    score += len(directory_matches) * 30

    # --------------------------------------------------------
    # 4. File Type
    # --------------------------------------------------------

    if ".component." in filepath:
        score += 30

    elif ".service." in filepath:
        score += 25

    elif ".helper." in filepath:
        score += 20

    elif ".constants." in filepath:
        score += 15

    if path.suffix.lower() == ".html":
        score += 15

    # --------------------------------------------------------
    # 5. Application Feature Code
    # --------------------------------------------------------

    if "/features/" in filepath:
        score += 20

    # --------------------------------------------------------
    # 6. Test Files
    # --------------------------------------------------------

    if filename.endswith(".spec.ts"):
        score -= 20

    # --------------------------------------------------------
    # 7. Evidence Relevance
    # --------------------------------------------------------

    line_lower = line.lower()

    # Generic technical evidence.
    # These bonuses are deliberately small.

    if "this." in line_lower:
        score += 5

    if "return " in line_lower:
        score += 5

    if "subscribe(" in line_lower:
        score += 5

    if "pipe(" in line_lower:
        score += 5

    return score


# ============================================================
# Main Search Function
# ============================================================

def search_code(
    keywords,
    project_path,
    max_results=100
):
    """
    Search Angular source code using ticket-specific terms.

    Returns ranked line matches.

    Existing callers remain compatible:

        search_code(keywords, project_path)
    """

    matches = []

    keywords = normalize_keywords(
        keywords
    )

    if not keywords:
        print(
            "Code Search: No meaningful keywords provided."
        )
        return []

    project_root = Path(project_path)

    if not project_root.exists():
        print(
            f"Code Search: Project path not found: "
            f"{project_root}"
        )
        return []

    print(
        "Code Search Keywords:",
        keywords
    )

    # --------------------------------------------------------
    # 1. Traverse Source Files
    # --------------------------------------------------------

    for file in project_root.rglob("*"):

        if not file.is_file():
            continue

        if file.name.lower() in EXCLUDED_FILES:
            continue

        if any(
            part.lower() in EXCLUDED_DIRS
            for part in file.parts
        ):
            continue

        if file.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue

        try:

            content = file.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            lines = content.splitlines()

            filepath = str(file)

            # ------------------------------------------------
            # 2. Match Individual Lines
            # ------------------------------------------------

            for line_number, line in enumerate(
                lines,
                start=1
            ):

                matched_keywords = [
                    keyword
                    for keyword in keywords
                    if keyword_matches(
                        keyword,
                        line
                    )
                ]

                if not matched_keywords:
                    continue

                # --------------------------------------------
                # 3. Score Match
                # --------------------------------------------

                score = calculate_score(
                    file_path=filepath,
                    line=line,
                    matched_keywords=matched_keywords,
                    all_keywords=keywords
                )

                # --------------------------------------------
                # 4. Evidence Flag
                # --------------------------------------------

                is_evidence = any(
                    pattern in line.lower()
                    for pattern in (
                        "if (",
                        "return ",
                        "subscribe(",
                        "pipe(",
                        "this.",
                        "[disabled]",
                        "permissionservice.can",
                    )
                )

                matches.append({
                    "file": filepath,
                    "line_number": line_number,
                    "keyword": ", ".join(
                        matched_keywords
                    ),
                    "score": score,
                    "code": line.strip(),
                    "is_evidence": is_evidence,
                })

        except OSError as error:

            print(
                f"Code Search: Unable to read "
                f"{file}: {error}"
            )

            continue

    # --------------------------------------------------------
    # 5. Sort by Relevance
    # --------------------------------------------------------

    matches.sort(
        key=lambda item: (
            item["score"],
            len(item["keyword"].split(", ")),
            item["is_evidence"],
        ),
        reverse=True
    )

    # --------------------------------------------------------
    # 6. Ensure File Diversity
    # --------------------------------------------------------

    # Prevent one large file from occupying
    # most of the search results.

    selected_matches = []

    file_counts = {}

    max_matches_per_file = 5

    for item in matches:

        file_path = item["file"]

        current_count = file_counts.get(
            file_path,
            0
        )

        if current_count >= max_matches_per_file:
            continue

        selected_matches.append(item)

        file_counts[file_path] = (
            current_count + 1
        )

        if len(selected_matches) >= max_results:
            break

    # --------------------------------------------------------
    # 7. Logging
    # --------------------------------------------------------

    print(
        f"Code Search: Found {len(matches)} "
        "matching lines."
    )

    print(
        f"Code Search: Returning "
        f"{len(selected_matches)} ranked matches."
    )

    print("\nTop Search Results:")

    for item in selected_matches[:10]:

        print(
            f"{item['score']:4} | "
            f"{Path(item['file']).name} | "
            f"Line {item['line_number']} | "
            f"{item['keyword']}"
        )

    return selected_matches