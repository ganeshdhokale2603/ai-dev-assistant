import subprocess
REPO_PATH = r"C:\Users\X489593\projects\oml-mfs-mdm-mastering-dmp-service"

def get_current_branch():

    result = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=REPO_PATH,
        capture_output=True,
        text=True
    )

    return result.stdout.strip()


def get_modified_files():

    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=REPO_PATH,
        capture_output=True,
        text=True
    )

    files = []

    for line in result.stdout.splitlines():
        if len(line) > 3:
            files.append(line[3:])

    return files


def get_recent_commits(limit=5):

    result = subprocess.run(
        [
            "git",
            "log",
            "--oneline",
            f"-{limit}"
        ],
        cwd=REPO_PATH,
        capture_output=True,
        text=True
    )

    return result.stdout.splitlines()

def get_changed_files():

    result = subprocess.run(
        [
            "git",
            "diff",
            "--name-only",
            "origin/development...HEAD"
        ],
        cwd=REPO_PATH,
        capture_output=True,
        text=True
    )

    return result.stdout.splitlines()