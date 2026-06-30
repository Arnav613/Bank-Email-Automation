import json
import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from agents.classifier import classify_email

TEST_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_emails.json")


def run_tests():
    with open(TEST_FILE) as f:
        test_cases = json.load(f)

    passed = 0
    failed = 0

    for i, case in enumerate(test_cases, 1):
        email = case["email"]
        expected = case["expected_intent"]

        try:
            result = classify_email(email)
            predicted = result["intent"]

            status = "PASS" if predicted == expected else "FAIL"
            if status == "PASS":
                passed += 1
            else:
                failed += 1

            print(f"\n[{i}] {status}")
            print(f"    Expected:  {expected}")
            print(f"    Predicted: {predicted}")
            print(f"    Account:   {result.get('account_number')}")
            print(f"    Customer:  {result.get('customer_name')}")
            print(f"    Urgency:   {result.get('urgency')}")

        except Exception as e:
            failed += 1
            print(f"\n[{i}] ERROR: {e}")

    print(f"\n{'='*40}")
    print(f"RESULTS: {passed}/{len(test_cases)} passed")
    print(f"{'='*40}")


if __name__ == "__main__":
    run_tests()