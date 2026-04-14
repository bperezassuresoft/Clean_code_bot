"""Orchestration for reading input, building prompts, calling LLM, and writing output."""
from pathlib import Path
import ast
from typing import Optional

from prompt_builder import build_prompt
from security import sanitize_input
from llm_wrapper import send_prompt
from utils import detect_language_from_extension, extract_fenced_code, emit_diff


def process_file(
    input_path: str,
    output_path: Optional[str] = None,
    provider: str = "openai",
    max_size: int = 64 * 1024,
    overwrite: bool = False,
    lang_override: Optional[str] = None,
    verbose: bool = False,
    diff_only: bool = False,
):
    inp = Path(input_path)
    if not inp.exists():
        raise FileNotFoundError(input_path)

    raw = inp.read_text(encoding="utf-8")

    sanitized, redactions = sanitize_input(raw, max_size=max_size)
    language = detect_language_from_extension(input_path, lang_override)
    system, user = build_prompt(language, inp.name, sanitized)

    if verbose:
        print("Sending prompt to LLM (sanitized). Redactions:", redactions)

    response = send_prompt(system, user, provider=provider)

    # Try to extract code from fenced block if present
    cleaned_code = extract_fenced_code(response)

    # Basic validation for Python
    if language == "python":
        try:
            ast.parse(cleaned_code)
        except SyntaxError as e:
            raise RuntimeError(f"Refactored Python code failed to parse: {e}")

    out_path = Path(output_path) if output_path else inp.with_name(inp.stem + ".cleaned" + inp.suffix)

    if diff_only:
        diff_output = emit_diff(raw, cleaned_code, filename=inp.name)
        print(diff_output)
        return {
            "input": str(inp),
            "output": None,
            "provider": provider,
            "language": language,
            "redactions": redactions,
            "diff": diff_output,
        }

    if out_path.exists() and not overwrite:
        raise FileExistsError(
            f"Output file already exists: {out_path}. Use --overwrite to replace it."
        )

    out_path.write_text(cleaned_code, encoding="utf-8")

    return {
        "input": str(inp),
        "output": str(out_path),
        "provider": provider,
        "language": language,
        "redactions": redactions,
    }
