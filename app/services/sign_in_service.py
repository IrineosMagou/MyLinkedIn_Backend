"""
Authentication Service for user sign-in.

Responsibilities:
- Validate user credentials
- Verify password hashes
- Determine authorization scopes
- Generate access tokens

This layer contains business logic only and depends on repository
interfaces for data access.
"""

from app.validation.passwd_hash import *
from app.validation.token_val import *
from app.models.user_models import CredentialsCheckModel
from app.repositories.user_credentials_repository import UserCredentialsRepository
from app.exceptions.credentials_exceptions import InvalidUsernameError, LogInUserError
from app.exceptions.exceptions import DatabaseError

class SignInService:
    def __init__(self, user_repo: UserCredentialsRepository):
        self.user_repo = user_repo

    def check_credentials(self, cred: CredentialsCheckModel) -> str:
        """Validate user sign-in credentials and return an access token."""
        try:
            check = self.user_repo.email_exists(cred.email)
            user = self.user_repo.fetch_user_for_auth(cred.email)
        except DatabaseError:
            raise LogInUserError()
        
        print(f"\n--------{check}")
        
        if not user:
            raise InvalidUsernameError()

        verify_psswd(cred.password, user.password_hash)

        scopes = ["user"]
        if user.is_admin:
            scopes.append("admin")

        access_token_expires = timedelta(minutes=30)

        return create_access_token(
            data={
                "sub": str(user.id),
                "scopes": scopes
            },
            expires_delta=access_token_expires,
        )