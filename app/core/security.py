import hashlib
import logging
from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import Settings

logger = logging.getLogger(__name__)


context = CryptContext(schemes=["argon2"])

def hash_password(password: str)->str:
    return context.hash(password)

def verify_password(password:str, hashed:str)->bool:
    try:
        return context.verify(password, hashed)
    except (ValueError, TypeError):
        logger.warning("Stored password hash could not be verified")
        return False


class InvalidTokenError(Exception):
    pass

def create_access_token(user_id: str, role:str, is_active:bool, settings: Settings) -> str:
    now = datetime.now(UTC)
    claims = {
        "sub" : user_id,
        "role":role,
        "is_active":is_active,
        "iat" : now,
        "exp" : now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(
        claims,
        settings.jwt_secret.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str, settings: Settings) -> str:
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            options={"require_sub": True, "require_exp": True},
        )
    except JWTError as exc:
        raise InvalidTokenError("Invalid or expired token") from exc

    user_id = claims["sub"]
    if not user_id:
        raise InvalidTokenError("Invalid or expired token")
    return user_id


def hash_invitation_token(token:str) ->str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()