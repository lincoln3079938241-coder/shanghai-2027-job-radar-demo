from public_demo.data import find_cross_source_candidates, load_sample_data
from scripts.benchmark_title_matching import evaluate_title_matching


def test_title_variant_recovers_both_original_bundled_records():
    samples, _ = load_sample_data()
    assert find_cross_source_candidates(samples, match_title_variants=False).empty
    matches = find_cross_source_candidates(samples)
    assert set(matches["job_title"]) == {"数据分析岗（脱敏示例）", "数据分析（脱敏示例）"}
    assert set(matches["record_id"]) == {"SAMPLE-001", "SAMPLE-010"}
    assert set(matches["match_rule"]) == {"title_variant"}
    assert matches["source_url"].nunique() == 2


def test_labeled_benchmark_recovers_bounded_variants_and_respects_hard_boundaries():
    score = evaluate_title_matching()
    assert (score["positive_pairs"], score["negative_pairs"]) == (8, 11)
    exact, variants = score["exact_title"], score["title_variants"]
    assert (exact["true_positive"], variants["true_positive"]) == (2, 6)
    assert exact["precision"] == variants["precision"] == 1.0
    assert exact["recall"] == 0.25 and variants["recall"] == 0.75
    assert variants["true_negative"] == 11 and variants["overmatched_pairs"] == []
    assert variants["missed_pairs"] == ["unsupported-role", "unsupported-synonym"]
