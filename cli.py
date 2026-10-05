import argparse
import json
from pathlib import Path

from src.learnpy_judge import evaluate


parser = argparse.ArgumentParser(description="Check Python source against a structural rubric")
parser.add_argument("source")
parser.add_argument("rubric")
args = parser.parse_args()

source = Path(args.source).read_text(encoding="utf-8")
rubric = json.loads(Path(args.rubric).read_text(encoding="utf-8"))

result = evaluate(source, rubric)

for check in result.checks:
    status = "PASS" if check.ok else "FAIL"
    print(f"{status} {check.name} — {check.detail}")

print()
print(f"Score: {result.score}")
print(f"Result: {'PASS' if result.passed else 'FAIL'}")

raise SystemExit(0 if result.passed else 1)
