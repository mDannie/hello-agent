import json
import sys
import time
from pathlib import Path

from hello_agent.agent import run_agent

EVAL_DIR = Path(__file__).parent


def load_all_cases() -> list[dict]:
    cases = []
    for path in sorted(EVAL_DIR.glob("*_evals.json")):
        cases.extend(json.loads(path.read_text(encoding="utf-8-sig")))
    return cases


def evaluate(use_live: bool = True) -> float:
    cases = load_all_cases()
    passed = 0

    print(f"Running {len(cases)} evals (live={use_live})...\n")
    for idx, case in enumerate(cases):
        if use_live and idx > 0:
            time.sleep(5)  # Stay under Gemini free-tier 15 RPM limit

        response = run_agent(case["prompt"], use_live=use_live)
        response_lower = response.lower()

        if not use_live:
            is_pass = "mock agent response" in response_lower
        else:
            is_pass = all(kw.lower() in response_lower for kw in case["expected_keywords"])

        status = "PASS" if is_pass else "FAIL"
        if is_pass:
            passed += 1
        print(f"[{status}] {case['id']} ({case['category']}): expected {case['expected_keywords']}")
        if not is_pass:
            print(f"   -> Got: {response}\n")

    score = (passed / len(cases)) * 100 if cases else 0.0
    print(f"\nFinal Eval Score: {passed}/{len(cases)} ({score:.1f}%)")
    return score


if __name__ == "__main__":
    live_mode = "--mock" not in sys.argv
    evaluate(use_live=live_mode)
