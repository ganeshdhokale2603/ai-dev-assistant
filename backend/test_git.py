from tools.git_tool import (
    get_current_branch,
    get_modified_files,
    get_recent_commits
)

print("Branch:")
print(get_current_branch())

print("\nModified Files:")
print(get_modified_files())

print("\nRecent Commits:")
print(get_recent_commits())