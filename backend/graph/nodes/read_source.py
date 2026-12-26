from pathlib import Path

from tools.file_reader import read_file_content


# ============================================================
# Configuration
# ============================================================

MAX_SOURCE_FILES = 15

MAX_FILE_CHARACTERS = 40000

SUPPORTED_EXTENSIONS = {
    ".ts",
    ".html",
    ".scss",
}

EXCLUDED_FILE_SUFFIXES = {
    ".spec.ts",
    ".test.ts",
}

EXCLUDED_DIRECTORIES = {
    "node_modules",
    ".git",
    "dist",
    ".angular",
    "coverage",
}


# ============================================================
# Helper Functions
# ============================================================

def normalize_path(path: str) -> str:
    """
    Normalize Windows and Unix file paths.
    """

    return str(path).replace("\\", "/").lower()


def is_supported_file(file_path: str) -> bool:
    """
    Check whether a source file should be loaded.
    """

    if not file_path:
        return False

    normalized = normalize_path(file_path)

    path = Path(file_path)

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return False

    if any(
        normalized.endswith(suffix)
        for suffix in EXCLUDED_FILE_SUFFIXES
    ):
        return False

    if any(
        directory in normalized.split("/")
        for directory in EXCLUDED_DIRECTORIES
    ):
        return False

    return True


def extract_file_path(item):
    """
    Support impacted_files entries as dictionaries
    or plain file paths.
    """

    if isinstance(item, str):
        return item

    if isinstance(item, dict):
        return item.get("file", "")

    return ""


def collect_files_to_read(state):
    """
    Collect relevant files in priority order.

    1. Ranked impacted_files
    2. Classified files
    3. Additional relevant categories

    Avoid duplicate paths.
    """

    selected_files = []
    seen = set()

    def add_file(item):

        file_path = extract_file_path(item)

        if not is_supported_file(file_path):
            return

        normalized = normalize_path(file_path)

        if normalized in seen:
            return

        seen.add(normalized)

        selected_files.append(file_path)

    # --------------------------------------------------------
    # 1. Ranked Search Results
    # --------------------------------------------------------

    impacted_files = state.get(
        "impacted_files",
        []
    )

    for item in impacted_files:
        add_file(item)

    # --------------------------------------------------------
    # 2. Classified Files
    # --------------------------------------------------------

    classified = state.get(
        "classified_files",
        {}
    )

    categories = [
        "ui",
        "dialog",
        "services",
        "config",
        "helpers",
        "rbac",
    ]

    for category in categories:

        for item in classified.get(
            category,
            []
        ):
            add_file(item)

    return selected_files[:MAX_SOURCE_FILES]


# ============================================================
# Main LangGraph Node
# ============================================================

def read_source_code(state):

    print("✅ Read Source Code Node")

    files_to_read = collect_files_to_read(
        state
    )

    print(
        f"Selected {len(files_to_read)} source files"
    )

    snippets = []

    failed_files = []

    # --------------------------------------------------------
    # Read Selected Files
    # --------------------------------------------------------

    for file_path in files_to_read:

        print(
            f"Reading: {file_path}"
        )

        try:

            content = read_file_content(
                file_path
            )

            if not isinstance(content, str):
                print(
                    f"Skipping invalid content: {file_path}"
                )
                failed_files.append(file_path)
                continue

            if not content.strip():
                print(
                    f"Skipping empty file: {file_path}"
                )
                continue

            original_length = len(content)

            # --------------------------------------------
            # Limit LLM Context Size
            # --------------------------------------------

            truncated = False

            if original_length > MAX_FILE_CHARACTERS:

                content = content[
                    :MAX_FILE_CHARACTERS
                ]

                truncated = True

            snippets.append({
                "file": file_path,
                "content": content,
                "truncated": truncated,
                "original_length": original_length,
            })

        except Exception as error:

            print(
                f"Failed to read {file_path}: {error}"
            )

            failed_files.append(
                file_path
            )

    # --------------------------------------------------------
    # Logging
    # --------------------------------------------------------

    print(
        f"Successfully loaded {len(snippets)} files"
    )

    if failed_files:

        print(
            f"Failed to load {len(failed_files)} files"
        )

        for file_path in failed_files:
            print(
                f"  - {file_path}"
            )

    # --------------------------------------------------------
    # Return State Update
    # --------------------------------------------------------

    return {
        "code_context": snippets
    }