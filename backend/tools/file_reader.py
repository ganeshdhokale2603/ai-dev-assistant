from pathlib import Path

def read_file_content(file_path, max_lines=300):

    try:

        path = Path(file_path)

        if not path.exists():
            return ""

        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        return "".join(lines[:max_lines])

    except Exception as ex:

        return f"ERROR: {str(ex)}"