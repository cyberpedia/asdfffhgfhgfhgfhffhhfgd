from datetime import UTC, datetime

from app.application.compliance.gdpr_service import GDPRService
from app.domain.privacy.models import AnonymizationService, PrivacyMode, SolveData, VisibilityFilter


def test_anonymization_consistency() -> None:
    service = AnonymizationService()
    name1 = service.get_display_name("team-123", PrivacyMode.ANONYMOUS)
    name2 = service.get_display_name("team-123", PrivacyMode.ANONYMOUS)
    assert name1 == name2


def test_visibility_filter_stealth_mode() -> None:
    filter_service = VisibilityFilter()
    solve = SolveData(
        team_id="team-1",
        team_name="Alpha",
        user_id="u1",
        challenge_id="chal-1",
        solved_at=datetime.now(UTC),
        score=100,
    )
    out = filter_service.filter_solve(solve, user_role="player", mode=PrivacyMode.STEALTH)
    assert out == {"challenge_id": "chal-1", "status": "solved"}


def test_gdpr_export_and_anonymize() -> None:
    gdpr = GDPRService(export_dir="/tmp/cerberus-test-exports")
    export = gdpr.request_export("u1", {"user_id": "u1", "email": "u1@example.com"})
    assert export.export_id

    row = {"user_id": "u1", "challenge_id": "c1"}
    anon = gdpr.anonymize_solve_record(row)
    assert anon["user_id"] is None
