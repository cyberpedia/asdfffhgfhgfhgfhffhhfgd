from app.domain.challenges.models import Challenge, ChallengeType
from app.domain.security.services import FlagVerifier
from app.domain.users.models import Role, User


def test_user_platform_management_roles() -> None:
    admin = User("1", "tenant", "admin", "a@x.com", "hash", Role.ADMIN)
    player = User("2", "tenant", "player", "p@x.com", "hash", Role.PLAYER)
    assert admin.can_manage_platform() is True
    assert player.can_manage_platform() is False


def test_challenge_unlock_logic() -> None:
    challenge = Challenge(
        id="c1",
        tenant_id="t1",
        title="Final",
        points=100,
        challenge_type=ChallengeType.STATIC,
        prerequisites=["a", "b"],
    )
    assert challenge.unlocked_by({"a", "b", "c"}) is True
    assert challenge.unlocked_by({"a"}) is False


def test_flag_verification() -> None:
    secret = "shared-secret"
    submitted = "FLAG{ok}"
    import hashlib
    import hmac

    expected = hmac.new(secret.encode(), submitted.encode(), hashlib.sha256).hexdigest()
    assert FlagVerifier.verify(submitted, expected, secret) is True
