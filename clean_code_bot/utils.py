"""Utility helpers for Clean Code Bot."""
import difflib
import re
from typing import Optional


def detect_language_from_extension(path: str, lang_override: Optional[str] = None) -> str:
    if lang_override:
        return lang_override.lower()
    ext = path.lower().rsplit(".", 1)[-1]
    mapping = {
        "py": "python",
        "js": "javascript",
        "ts": "typescript",
        "java": "java",
        "go": "go",
        "rb": "ruby",
    }
    return mapping.get(ext, ext)


def extract_fenced_code(text: str) -> str:
    """Extract the first fenced code block from the text. If none found, return the original text.

    Handles fences like ```lang\n...\n``` or ```\n...\n```.
    """
    m = re.search(r"```(?:[a-zA-Z0-9_+-]*)\n(.*?)```", text, flags=re.DOTALL)
    if m:
        return m.group(1).strip()
    return text.strip()


def emit_diff(original: str, cleaned: str, filename: str = "file") -> str:
    """Return a unified diff string comparing original to cleaned code."""
    diff = difflib.unified_diff(
        original.splitlines(keepends=True),
        cleaned.splitlines(keepends=True),
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
    )
    return "".join(diff)
