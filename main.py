import argparse
import json
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from workflows.email_pipeline import process_email


def run_single_email(email_text: str):
    result = process_email(email_text)
    print("=" * 60)
    print("REPLY EMAIL")
    print("=" * 60)
    print(result["reply"])
    print("=" * 60)


def run_from_file(filepath: str, index: int = None):
    with open(filepath) as f:
        test_cases = json.load(f)

    if index is not None:
        cases_to_run = [test_cases[index]]
    else:
        cases_to_run = test_cases

    for i, case in enumerate(cases_to_run):
        print(f"\n{'#'*60}")
        print(f"EMAIL {i + 1}/{len(cases_to_run)} (expected: {case.get('expected_intent', 'n/a')})")
        print(f"{'#'*60}")
        run_single_email(case["email"])


def run_interactive():
    print("Bank Email Automation -- Interactive Mode")
    print("Paste a customer email below. Type END on its own line when done.\n")

    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    email_text = "\n".join(lines)
    run_single_email(email_text)


def main():
    parser = argparse.ArgumentParser(description="Bank Email Automation Pipeline")
    parser.add_argument("--email", type=str, help="A single email text to process")
    parser.add_argument("--file", type=str, help="Path to a JSON file of test emails")
    parser.add_argument("--index", type=int, default=None, help="Run only this index from --file")
    parser.add_argument("--interactive", action="store_true", help="Paste an email interactively")

    args = parser.parse_args()

    if args.email:
        run_single_email(args.email)
    elif args.file:
        run_from_file(args.file, args.index)
    elif args.interactive:
        run_interactive()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()