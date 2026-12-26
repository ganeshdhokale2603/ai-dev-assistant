from pathlib import Path


# ============================================================
# Configuration
# ============================================================

SUPPORTED_EXTENSIONS = {
    ".ts",
    ".html",
    ".scss",
}

EXCLUDED_DIRECTORIES = {
    "node_modules",
    ".git",
    "dist",
    ".angular",
    "coverage",
    ".venv",
}

EXCLUDED_FILES = {
    "main.server.ts",
    "polyfills.ts",
}

TEST_SUFFIXES = (
    ".spec.ts",
    ".test.ts",
)

RBAC_KEYWORDS = (
    "permissions.ts",
    "permission.service",
    "auth.guard",
    "/security/",
    "/rbac/",
    "rbac.component",
)

DIALOG_KEYWORDS = (
    "dialog",
    "modal",
    "popup",
)

SERVICE_SUFFIXES = (
    ".service.ts",
    ".api.ts",
    ".repository.ts",
)

CONFIG_SUFFIXES = (
    ".constants.ts",
    ".config.ts",
    ".configuration.ts",
    ".routes.ts",
    ".model.ts",
    ".types.ts",
    ".interface.ts",
)

HELPER_SUFFIXES = (
    ".helper.ts",
    ".helpers.ts",
    ".util.ts",
    ".utils.ts",
    ".factory.ts",
    ".selector.ts",
    ".selectors.ts",
    ".mapper.ts",
    ".adapter.ts",
)

UI_SUFFIXES = (
    ".component.ts",
    ".component.html",
    ".component.scss",
    ".directive.ts",
    ".pipe.ts",
)


# ============================================================
# Helper Functions
# ============================================================

def normalize_path(file_path):
    """
    Normalize Windows and Unix paths.
    """

    return str(file_path).replace("\\", "/").lower().strip()


def extract_file_path(item):
    """
    Support impacted_files entries as dictionaries
    or plain strings.
    """

    if isinstance(item, str):
        return item

    if isinstance(item, dict):
        return item.get("file", "")

    return ""


def is_supported_file(file_path):
    """
    Check whether a file is eligible for classification.
    """

    if not file_path:
        return False

    normalized = normalize_path(file_path)

    file_name = normalized.split("/")[-1]

    if any(
        directory in normalized.split("/")
        for directory in EXCLUDED_DIRECTORIES
    ):
        return False

    if file_name in EXCLUDED_FILES:
        return False

    return any(
        file_name.endswith(extension)
        for extension in SUPPORTED_EXTENSIONS
    )


def classify_file_type(file_path):
    """
    Classify an Angular source file based on
    its path and filename.

    Classification is independent of Jira ticket type.
    """

    normalized = normalize_path(file_path)

    file_name = normalized.split("/")[-1]

    # --------------------------------------------------------
    # 1. Tests
    # --------------------------------------------------------

    if file_name.endswith(TEST_SUFFIXES):
        return "tests"

    # --------------------------------------------------------
    # 2. RBAC / Security
    # --------------------------------------------------------

    if any(
        keyword in normalized
        for keyword in RBAC_KEYWORDS
    ):
        return "rbac"

    # --------------------------------------------------------
    # 3. Dialogs
    # --------------------------------------------------------

    if any(
        keyword in normalized
        for keyword in DIALOG_KEYWORDS
    ):
        return "dialog"

    # --------------------------------------------------------
    # 4. Services
    # --------------------------------------------------------

    if file_name.endswith(SERVICE_SUFFIXES):
        return "services"

    # --------------------------------------------------------
    # 5. Configuration / Models
    # --------------------------------------------------------

    if file_name.endswith(CONFIG_SUFFIXES):
        return "config"

    # --------------------------------------------------------
    # 6. Helpers / Factories / Selectors
    # --------------------------------------------------------

    if file_name.endswith(HELPER_SUFFIXES):
        return "helpers"

    # --------------------------------------------------------
    # 7. UI Components
    # --------------------------------------------------------

    if file_name.endswith(UI_SUFFIXES):
        return "ui"

    # --------------------------------------------------------
    # 8. Other TypeScript / HTML / SCSS Files
    # --------------------------------------------------------

    return "other"


# ============================================================
# Main LangGraph Node
# ============================================================

def classify_files(state):

    print("✅ Classify Files Node")

    files = state.get(
        "impacted_files",
        []
    )

    result = {
        "ui": [],
        "dialog": [],
        "rbac": [],
        "services": [],
        "config": [],
        "helpers": [],
        "tests": [],
        "other": [],
        "ignore": [],
    }

    seen = set()

    # --------------------------------------------------------
    # 1. Classify Ranked Search Results
    # --------------------------------------------------------

    for item in files:

        file_path = extract_file_path(
            item
        )

        if not file_path:
            continue

        normalized = normalize_path(
            file_path
        )

        # Avoid duplicate files.
        if normalized in seen:
            continue

        seen.add(normalized)

        # Preserve existing search metadata.
        if isinstance(item, dict):
            file_data = item.copy()
        else:
            file_data = {
                "file": file_path
            }

        # ----------------------------------------------------
        # 2. Filter Unsupported Files
        # ----------------------------------------------------

        if not is_supported_file(file_path):

            result["ignore"].append(
                file_data
            )

            continue

        # ----------------------------------------------------
        # 3. Determine Category
        # ----------------------------------------------------

        category = classify_file_type(
            file_path
        )

        result[category].append(
            file_data
        )

    # --------------------------------------------------------
    # 4. Logging
    # --------------------------------------------------------

    print("\n=== FILE CLASSIFICATION ===")

    for category, items in result.items():

        print(
            f"{category.upper():10}: {len(items)}"
        )

    print("\n=== CLASSIFIED FILES ===")

    for category, items in result.items():

        if not items:
            continue

        print(
            f"\n{category.upper()}:"
        )

        for item in items[:10]:

            print(
                f"  - {item['file']}"
            )

    # --------------------------------------------------------
    # 5. Return LangGraph State Update
    # --------------------------------------------------------

    return {
        "classified_files": result
    }