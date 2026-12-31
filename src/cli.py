"""Run the deterministic assessment against a local JSON artifact."""
import argparse
import json
from pathlib import Path
import sys

from .analysis import assess
from .core import InputError


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='local JSON fixture')
    args = parser.parse_args(argv)
    try:
        if args.input.stat().st_size > 2_000_000:
            raise InputError('input exceeds 2 MB limit')
        result = assess(json.loads(args.input.read_text(encoding='utf-8')))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f'Assessment rejected: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
