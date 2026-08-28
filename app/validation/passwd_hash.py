from passlib.context import CryptContext
from app.exceptions.credentials_exceptions import InvalidPasswordError

pwd_context = CryptContext(schemes=["bcrypt"] , deprecated = "auto")


def get_psswd_hash(psswd):
    return pwd_context.hash(psswd)

def verify_psswd(plain: str, hashed: str) -> bool:
    try:
        if not pwd_context.verify(plain, hashed):
            raise InvalidPasswordError("Incorrect password")
        return True
    except ValueError:
        # This means the hash format is invalid/corrupted
        raise ValueError("Invalid password hash")