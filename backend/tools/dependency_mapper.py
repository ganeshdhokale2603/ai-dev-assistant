import re


def extract_imports(content: str):

    imports = []

    pattern = (
        r"import\s+.*?\s+from\s+['\"](.*?)['\"]"
    )

    matches = re.findall(
        pattern,
        content
    )

    for match in matches:

        imports.append(match)

    return imports
