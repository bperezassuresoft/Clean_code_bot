import argparse
import sys
from pathlib import Path

from refactor_engine import process_file


def parse_args():
    parser = argparse.ArgumentParser(description="Clean Code Bot - refactor and document source code using an LLM")
    parser.add_argument("--input", "-i", required=True, help="Path to the input source file")
    parser.add_argument("--output", "-o", help="Path for the cleaned output file")
    parser.add_argument("--provider", choices=["openai", "groq"], default="openai", help="LLM provider to use")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    parser.add_argument("--max-size", type=int, default=64 * 1024, help="Maximum input size in bytes (default 64KB)")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite the input file with the cleaned output")
    parser.add_argument("--lang", help="Override language detection (e.g. python, javascript)")
    parser.add_argument("--diff", action="store_true", help="Print a unified diff to stdout instead of writing the output file")
    return parser.parse_args()


def main():
    args = parse_args()
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Input file not found: {input_path}")
        sys.exit(2)

    output_path = None
    if args.output:
        output_path = Path(args.output)
    else:
        suffix = input_path.suffix
        output_path = input_path.with_name(input_path.stem + ".cleaned" + suffix)

    try:
        summary = process_file(
            str(input_path),
            str(output_path),
            provider=args.provider,
            max_size=args.max_size,
            overwrite=args.overwrite,
            lang_override=args.lang,
            verbose=args.verbose,
            diff_only=args.diff,
        )
        if args.verbose:
            print(summary)
        if not args.diff:
            print(f"Cleaned file written to: {output_path}")
    except Exception as e:
        print(f"Error: {e}")
        if args.verbose:
            raise
        sys.exit(1)


if __name__ == "__main__":
    main()
