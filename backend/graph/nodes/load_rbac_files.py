import os

from tools.file_reader import read_file_content


PROJECT_PATH = (
    r"C:\Users\X489593\projects"
    r"\oml-mfs-mdm-mastering-dmp-service"
)

EXCLUDED_DIRS = {
    "node_modules",
    ".git",
    "dist",
    "coverage",
    ".angular",
    ".vscode",
    "__pycache__"
}


def load_rbac_files(state):

    print("✅ Load RBAC Files Node")

    code_context = state.get(
        "code_context",
        []
    )

    existing_files = {
        file["file"]
        for file in code_context
    }

    loaded_count = 0

    rbac_files = []

    for root, dirs, files in os.walk(
        PROJECT_PATH
    ):

        dirs[:] = [
            d for d in dirs
            if d not in EXCLUDED_DIRS
        ]

        for file_name in files:

            file_lower = file_name.lower()

            if not file_lower.endswith(".ts"):
                continue

            if not (
                "permission.service" in file_lower
                or "permissions" in file_lower
                or "authentication.service" in file_lower
                or "auth.service" in file_lower
                or "authorization.service" in file_lower
                or "rbac" in file_lower
                or "role-based" in file_lower
            ):
                continue

            full_path = os.path.join(
                root,
                file_name
            )

            if full_path in existing_files:
                continue

            try:

                print(
                    f"Loading RBAC File: "
                    f"{file_name}"
                )

                content = read_file_content(
                    full_path
                )

                if not content:
                    continue

                code_context.append(
                    {
                        "file": full_path,
                        "content": content,
                    }
                )

                rbac_files.append(
                    {
                        "file": full_path,
                        "content": content,
                    }
                )

                loaded_count += 1

            except Exception as ex:

                print(
                    f"Failed loading "
                    f"{file_name}: {ex}"
                )

    print(
        f"Loaded {loaded_count} RBAC files"
    )

    print(
        f"Total files in context: "
        f"{len(code_context)}"
    )

    state["code_context"] = code_context

    return {
    "code_context": code_context,
    "rbac_files": rbac_files
}