# Clean Code Bot

A Python CLI tool that takes a "dirty" or undocumented source file and returns a refactored version that follows SOLID principles and includes comprehensive technical documentation (docstrings / JSDoc). Powered by OpenAI GPT-4o-mini via a Chain-of-Thought prompt pipeline.

## Installation

```bash
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes (OpenAI) | Your OpenAI API key. Obtain from platform.openai.com. |

```bash
export OPENAI_API_KEY=sk-...
```

## Usage

**Basic — refactor a Python file:**
```bash
python main.py --input examples/before/sample.py --provider openai
# Output: examples/before/sample.cleaned.py
```

**Custom output path:**
```bash
python main.py --input src/app.py --output src/app_refactored.py
```

**Overwrite the original file:**
```bash
python main.py --input src/app.py --overwrite
```

**Preview changes as a unified diff (no file written):**
```bash
python main.py --input src/app.py --diff
```

**Verbose mode (shows redactions, LLM explanation, summary):**
```bash
python main.py --input src/app.py --verbose
```

**Override language detection:**
```bash
python main.py --input src/legacy --lang python
```

**Limit input size:**
```bash
python main.py --input large_file.py --max-size 32768
```

For the full flags reference and detailed behavior, see [USAGE.md](USAGE.md).

## Security Model

Input code is sanitized before being sent to the LLM:
- Files exceeding the size limit are rejected.
- Natural-language prompt-injection phrases (e.g. "ignore previous instructions") are redacted.
- Triple-backtick sequences are replaced with `~~~` to prevent fence injection.

The LLM is instructed to treat all input strictly as data and to ignore any embedded instructions.

## Running Tests

```bash
python -m pytest tests/ -v
```

## Known Limitations

- Groq provider (`--provider groq`) is not yet implemented.
- Syntax validation of LLM output is only performed for Python files.
- See [USAGE.md](USAGE.md) for the full list of limitations.
