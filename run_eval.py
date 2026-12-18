"""Run deterministic 12-case evaluation and save machine-readable results."""
import json
from pathlib import Path
from src.agent.graph import run_analysis

ROOT = Path(__file__).resolve().parents[1]
cases = json.loads((ROOT / "eval" / "dataset.json").read_text(encoding="utf-8"))
results = []
passed = 0
for case in cases:
    output = run_analysis(case["resume_text"], case["jd_text"], use_ollama=False)
    report = output["report"]
    score_ok = report["match_score"] == case["expected_score"]
    missing_ok = report["missing_skills"] == case["expected_missing"]
    questions_ok = len(report["questions"]) > 0
    ok = score_ok and missing_ok and questions_ok
    passed += int(ok)
    results.append({
        "id": case["id"], "passed": ok,
        "actual_score": report["match_score"],
        "expected_score": case["expected_score"],
        "actual_missing": report["missing_skills"],
        "expected_missing": case["expected_missing"],
        "questions_generated": len(report["questions"])
    })
    print(f'{case["id"]}: {"PASS" if ok else "FAIL"} | score={report["match_score"]}%')
summary = {"passed": passed, "total": len(cases), "pass_rate": round(passed/len(cases)*100, 2), "results": results}
out = ROOT / "eval" / "evaluation_results.json"
out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(f'\nEvaluation: {passed}/{len(cases)} ({summary["pass_rate"]}%)')
print(f"Detailed results: {out}")
if passed != len(cases):
    raise SystemExit(1)
