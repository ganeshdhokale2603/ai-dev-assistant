from tools.git_tool import (
    get_current_branch,
    get_modified_files,
    get_recent_commits,
    get_changed_files
)


def git_analysis(state):

    print("✅ Git Analysis Node")

    return {
        "git_branch": get_current_branch(),
        "modified_files": get_modified_files(),
        "changed_files": get_changed_files(),
        "recent_commits": get_recent_commits()
    }
