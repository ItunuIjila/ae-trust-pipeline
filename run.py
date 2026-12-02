"""One command to rebuild everything:  python run.py

Try a failure on purpose:            python run.py --scenario duplicate
"""
import argparse
import sys

from pipeline.build import build
from pipeline.scenarios import SCENARIOS


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=sorted(SCENARIOS),
                        help="run on a deliberately altered COPY of the data")
    args = parser.parse_args()
    code = build(args.scenario)
    flag = f" -- --build {args.scenario}" if args.scenario else ""
    print(f"\n{'All checks passed.' if code == 0 else 'CHECKS FAILED.'}"
          f"  Dashboard: streamlit run app.py{flag}")
    sys.exit(code)


if __name__ == "__main__":
    main()
