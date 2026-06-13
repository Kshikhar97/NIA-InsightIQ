import re


def extract_section(text, heading):

    pattern = rf"# {heading}(.*?)(?=\n# |\Z)"

    match = re.search(
        pattern,
        text,
        re.DOTALL
    )

    if match:

        return match.group(1).strip()

    return "Unknown"