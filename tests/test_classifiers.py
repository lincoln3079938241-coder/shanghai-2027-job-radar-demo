from backend.classifiers import GraduationYearClassifier, JobTypeClassifier, ShanghaiLocationClassifier


def test_graduation_year_classifier_detects_2027_context():
    result = GraduationYearClassifier().classify(
        {
            "program_name": "2027届秋季校园招聘",
            "job_title": "数据分析培训生",
            "job_description": "支持业务分析",
            "job_requirements": "2026年9月至2027年8月毕业",
        }
    )
    assert result.graduation_year == 2027
    assert result.confidence >= 0.8


def test_location_classifier_detects_shanghai_district_and_remote():
    result = ShanghaiLocationClassifier().classify({"locations_raw": "上海市浦东新区张江", "job_title": "算法工程师"})
    assert result.is_shanghai is True
    assert "浦东" in result.normalized_location

    remote = ShanghaiLocationClassifier().classify({"locations_raw": "远程", "job_title": "数据分析"})
    assert remote.is_shanghai is False


def test_job_type_classifier():
    result = JobTypeClassifier().classify({"job_title": "供应链数据分析", "job_requirements": "SQL Tableau"})
    assert result.category in {"数据分析", "供应链分析"}
