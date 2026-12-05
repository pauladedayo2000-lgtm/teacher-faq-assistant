"""Run all test questions and write the evaluation table to evaluation.md."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.retriever import Retriever  # noqa: E402
from cases import CASES  # noqa: E402


def main():
    retriever = Retriever()
    rows = []
    totals = {}
    for question, expected, kind in CASES:
        result = retriever.search(question)
        if result["answer_found"]:
            top = result["results"][0]
            actual = top["id"]
            actual_file = top["doc_file"]
            score = top["score"]
        else:
            actual = f"NO ANSWER ({result['reason']})"
            actual_file = None
            score = result["best_score"]

        passed = (actual_file == expected) if expected else (not result["answer_found"])
        totals.setdefault(kind, [0, 0])
        totals[kind][1] += 1
        totals[kind][0] += int(passed)

        label = question.strip() or "(empty input)"
        if len(label) > 45:
            label = label[:42] + "..."
        expected_label = expected if expected else "NO ANSWER"
        rows.append(
            f"| {len(rows) + 1} | {kind} | {label} | {expected_label} | {actual} | {score} | {'Pass' if passed else 'FAIL'} |"
        )

    passed_all = sum(v[0] for v in totals.values())
    total_all = sum(v[1] for v in totals.values())

    lines = [
        "| # | Type | Question | Expected | Actual | Score | Result |",
        "|---|---|---|---|---|---|---|",
        *rows,
        "",
        f"**Overall: {passed_all} of {total_all} passed.**",
        "",
    ]
    for kind, (ok, n) in totals.items():
        lines.append(f"- {kind}: {ok} of {n}")

    output = "\n".join(lines)
    (ROOT / "evaluation.md").write_text(output, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()