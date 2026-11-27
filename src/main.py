"""Command-line interface: read stdin, translate, write JSON."""

import argparse
import json
from pathlib import Path
import sys

from .errors import ConfigError
from .translator import translate


def make_argument_parser() -> argparse.ArgumentParser:
    """Describe the available command-line option."""
    parser = argparse.ArgumentParser(
        description="Преобразование учебной конфигурации в JSON"
    )
    parser.add_argument(
        "-o", "--output", type=Path, required=True,
        help="Путь к выходному JSON-файлу",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Convert standard input and return an operating-system exit code."""
    args = make_argument_parser().parse_args(argv)
    try:
        values = translate(sys.stdin.read())
        args.output.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(values, ensure_ascii=False, indent=2)
        args.output.write_text(content + "\n", encoding="utf-8")
    except (ConfigError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"Сохранён файл {args.output} (констант: {len(values)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
