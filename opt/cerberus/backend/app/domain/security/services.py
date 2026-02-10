import hashlib
import hmac
from datetime import UTC, datetime, timedelta

from argon2 import PasswordHasher
from jose import jwt


class PasswordService:
    def __init__(self) -> None:
        self._hasher = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=2)

    def hash_password(self, plain_password: str) -> str:
        return self._hasher.hash(plain_password)

    def verify_password(self, plain_password: str, password_hash: str) -> bool:
        try:
            return self._hasher.verify(password_hash, plain_password)
        except Exception:
            return False


class TokenService:
    def __init__(self, jwt_secret: str, algorithm: str = "HS256") -> None:
        self._jwt_secret = jwt_secret
        self._algorithm = algorithm

    def create_access_token(self, subject: str, role: str, expires_minutes: int = 60) -> str:
        exp = datetime.now(UTC) + timedelta(minutes=expires_minutes)
        payload = {"sub": subject, "role": role, "exp": int(exp.timestamp())}
        return jwt.encode(payload, self._jwt_secret, algorithm=self._algorithm)

    def decode_token(self, token: str) -> dict[str, str | int]:
        decoded = jwt.decode(token, self._jwt_secret, algorithms=[self._algorithm])
        return {"sub": str(decoded["sub"]), "role": str(decoded["role"]), "exp": int(decoded["exp"])}


class FlagVerifier:
    @staticmethod
    def verify(submitted_flag: str, expected_hmac: str, secret: str) -> bool:
        digest = hmac.new(secret.encode(), submitted_flag.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(digest, expected_hmac)
