import importlib.util
import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from hello_agent import agent
from hello_agent.tools import genomics, literature

EVAL_DIR = Path(__file__).parent
RESULTS_DIR = EVAL_DIR / "results"

OFFLINE_TOOLS = {
    "analyze_sequence": genomics.analyze_sequence,
    "analyze_differential_expression": genomics.analyze_differential_expression,
    "predict_cancer_subtype": genomics.predict_cancer_subtype,
    "query_biomedical_rag": literature.query_biomedical_rag,
}


def load_all_cases() -> list[dict]:
    cases = []
    for path in sorted(EVAL_DIR.glob("*_evals.json")):
        cases.extend(json.loads(path.read_text(encoding="utf-8-sig")))
    return cases


def _keywords_ok(text: str, case: dict) -> bool:
    return all(kw.lower() in text.lower() for kw in case["expected_keywords"])


def _has_extra(extra: str | None) -> bool:
    if not extra:
        return True
    if extra == "esm":
        return (
            importlib.util.find_spec("torch") is not None
            and importlib.util.find_spec("transformers") is not None
        )
    return True


def _save_results(records: list[dict], passed: int, ran: int) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    payload = {
        "timestamp": stamp,
        "model": agent.MODEL,
        "passed": passed,
        "total": ran,
        "cases": records,
    }
    out = RESULTS_DIR / f"live_{stamp}.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved results to {out}")


def _evaluate(use_live: bool) -> float:
    cases = load_all_cases()
    mode = "live" if use_live else "offline"
    print(f"Running {len(cases)} evals ({mode})...\n")

    passed = 0
    skipped = 0
    records = []
    for idx, case in enumerate(cases):
        missing: list[str] = []
        if use_live:
            if not _has_extra(case.get("optional_extra")):
                skipped += 1
                print(
                    f"[SKIP] {case['id']} ({case['category']}): "
                    f"optional extra '{case['optional_extra']}' not installed"
                )
                continue
            if idx > 0:
                time.sleep(5)
            agent.TOOL_CALLS.clear()
            output = agent.run_agent(case["prompt"], use_live=True)
            called = list(agent.TOOL_CALLS)
            missing = [t for t in case.get("expected_tools", []) if t not in called]
            is_pass = _keywords_ok(output, case) and not missing
        else:
            direct = case.get("direct_call")
            if not direct:
                skipped += 1
                print(f"[SKIP] {case['id']} ({case['category']}): needs network or live model")
                continue
            output = OFFLINE_TOOLS[direct["tool"]](**direct["args"])
            called = [direct["tool"]]
            is_pass = _keywords_ok(output, case)

        if is_pass:
            passed += 1
        status = "PASS" if is_pass else "FAIL"
        print(f"[{status}] {case['id']} ({case['category']}): expected {case['expected_keywords']}")
        if missing:
            print(f"   -> Expected tools not called: {missing} (called: {called})")
        if not is_pass:
            print(f"   -> Got: {output}\n")
        records.append(
            {
                "id": case["id"],
                "passed": is_pass,
                "tools_called": called,
                "answer": output[:500],
            }
        )

    ran = len(cases) - skipped
    score = (passed / ran) * 100 if ran else 0.0
    note = f" [{skipped} skipped]" if skipped else ""
    print(f"\nFinal Eval Score: {passed}/{ran} ({score:.1f}%){note}")
    if use_live:
        _save_results(records, passed, ran)
    return score


def evaluate(use_live: bool = True) -> float:
    if use_live:
        return _evaluate(True)
    with tempfile.TemporaryDirectory() as tmp, patch.dict(
        os.environ, {"BIOMEDICAL_KB_PATH": str(Path(tmp) / "kb.json")}
    ):
        return _evaluate(False)


if __name__ == "__main__":
    evaluate(use_live="--mock" not in sys.argv)