import logging
from passlib.context import CryptContext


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