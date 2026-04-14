import pytest
from utils import detect_language_from_extension, extract_fenced_code, emit_diff


@pytest.mark.parametrize("path,expected", [
    ("script.py",  "python"),
    ("app.js",     "javascript"),
    ("index.ts",   "typescript"),
    ("Main.java",  "java"),
    ("server.go",  "go"),
    ("helper.rb",  "ruby"),
    ("data.xyz",   "xyz"),
])
def test_detect_language_known_extensions(path, expected):
    assert detect_language_from_extension(path) == expected


def test_detect_language_override():
    assert detect_language_from_extension("app.js", lang_override="python") == "python"


def test_extract_fenced_code_with_fence():
    text = "Some text\n```python\ndef foo(): pass\n```\nExplanation"
    assert extract_fenced_code(text) == "def foo(): pass"


def test_extract_fenced_code_no_fence():
    text = "def foo(): pass"
    assert extract_fenced_code(text) == "def foo(): pass"


def test_extract_fenced_code_unlabelled_fence():
    text = "```\nx = 1\n```"
    assert extract_fenced_code(text) == "x = 1"


def test_emit_diff_shows_changes():
    original = "x = 1\n"
    cleaned = "x = 2\n"
    diff = emit_diff(original, cleaned, filename="sample.py")
    assert "-x = 1" in diff
    assert "+x = 2" in diff
    assert "a/sample.py" in diff
    assert "b/sample.py" in diff


def test_emit_diff_identical_returns_empty():
    code = "x = 1\n"
    assert emit_diff(code, code, filename="f.py") == ""
