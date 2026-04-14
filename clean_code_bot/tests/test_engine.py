import pytest
from refactor_engine import process_file
from unittest.mock import patch
from pathlib import Path


def test_process_file_with_mocked_llm(tmp_path):
    src = tmp_path / "sample.py"
    src.write_text("def f():\n    pass\n")
    out = tmp_path / "sample.cleaned.py"

    mocked_response = "```python\ndef f():\n    \"\"\"Example docstring\"\"\"\n    pass\n```\n\nRefactor: added docstring."

    with patch("refactor_engine.send_prompt", return_value=mocked_response):
        summary = process_file(str(src), str(out), provider="openai")
        assert summary["output"] == str(out)
        assert Path(summary["output"]).exists()
        assert '"""Example docstring"""' in Path(summary["output"]).read_text()


def test_process_file_raises_for_missing_input():
    with pytest.raises(FileNotFoundError):
        process_file("/non/existent/path.py", "/tmp/out.py")


def test_process_file_raises_for_invalid_python_syntax(tmp_path):
    src = tmp_path / "bad.py"
    src.write_text("def good():\n    pass\n")
    out = tmp_path / "bad.cleaned.py"
    broken_response = "```python\ndef broken(:\n    pass\n```"
    with patch("refactor_engine.send_prompt", return_value=broken_response):
        with pytest.raises(RuntimeError, match="failed to parse"):
            process_file(str(src), str(out))


def test_process_file_raises_when_overwriting_existing_without_flag(tmp_path):
    src = tmp_path / "src.py"
    existing_out = tmp_path / "other.py"
    src.write_text("x = 1\n")
    existing_out.write_text("already here\n")
    valid_response = "```python\nx = 1\n```"
    with patch("refactor_engine.send_prompt", return_value=valid_response):
        with pytest.raises(FileExistsError):
            process_file(str(src), str(existing_out), overwrite=False)


def test_process_file_non_python_skips_ast_validation(tmp_path):
    src = tmp_path / "app.js"
    src.write_text("var x = 1;\n")
    out = tmp_path / "app.cleaned.js"
    valid_response = "```javascript\nconst x = 1;\n```"
    with patch("refactor_engine.send_prompt", return_value=valid_response):
        summary = process_file(str(src), str(out))
        assert summary["language"] == "javascript"
        assert out.exists()
