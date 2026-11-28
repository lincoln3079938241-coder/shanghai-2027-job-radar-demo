from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from public_demo.data import CONFLICT_FIELDS, MATCH_FIELDS, REVIEW_COLUMNS, find_cross_source_candidates


FIXTURE = Path(__file__).resolve().parents[1] / "data" / "title_matching_fixture.json"


def build_pair(case: dict) -> pd.DataFrame:
    fields = set(MATCH_FIELDS) | set(CONFLICT_FIELDS) | (set(REVIEW_COLUMNS) - {
        "review_group", "match_rule", "conflicting_fields",
    })
    defaults = dict.fromkeys(sorted(fields), "")
    defaults.update(company_name="示例企业A", city="上海", recruitment_stage="秋招观察", graduation_year="2027")
    return pd.DataFrame([
        {**defaults, "record_id": "first", "source_url": "https://source-one.example/post", **case["left"]},
        {**defaults, "record_id": "second", "source_url": "https://source-two.example/post", **case["right"]},
    ])


def _score(cases: list[dict], *, match_title_variants: bool) -> dict:
    counts = {"true_positive": 0, "true_negative": 0, "false_positive": 0, "false_negative": 0}
    missed = []
    overmatched = []
    for case in cases:
        matches = find_cross_source_candidates(build_pair(case), match_title_variants=match_title_variants)
        if not matches.empty:
            assert len(matches) == 2 and matches["review_group"].nunique() == 1, case["id"]
            if case["expected"]:
                counts["true_positive"] += 1
            else:
                counts["false_positive"] += 1
                overmatched.append(case["id"])
        elif case["expected"]:
            counts["false_negative"] += 1
            missed.append(case["id"])
        else:
            counts["true_negative"] += 1

    tp = counts["true_positive"]
    predicted = tp + counts["false_positive"]
    expected = tp + counts["false_negative"]
    return {
        **counts,
        "precision": tp / predicted if predicted else None,
        "recall": tp / expected if expected else None,
        "missed_pairs": missed,
        "overmatched_pairs": overmatched,
    }


def evaluate_title_matching() -> dict:
    cases = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return {
        "scope": "Hand-labeled synthetic pairs",
        "positive_pairs": sum(case["expected"] for case in cases),
        "negative_pairs": sum(not case["expected"] for case in cases),
        "exact_title": _score(cases, match_title_variants=False),
        "title_variants": _score(cases, match_title_variants=True),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_title_matching(), ensure_ascii=False, indent=2))
