from backend.services.verification import OfficialVerificationService


def test_official_verification_scores():
    service = OfficialVerificationService()
    assert service.score_source("company_official", 100, True).status == "official_confirmed"
    assert service.score_source("university", 85).score == 85
    assert service.score_source("manual_submission", 40).status == "pending_verification"
