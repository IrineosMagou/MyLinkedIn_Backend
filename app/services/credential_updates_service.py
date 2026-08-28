from app.validation.passwd_hash import *
from app.repositories.user_credentials_repository import *
from app.models.user_credentials_models import ChangePasswordModel, ChangeEmailModel
from app.exceptions.credentials_exceptions import *

class ChangesCredentialsService():

    def __init__(self, repo: UserCredentialsRepository):
        self.repo = repo

    def change_password(
            self,
            password: ChangePasswordModel
    ):
        try:
            old_password = self.repo.fetch_user_password(password.id)
            verify_psswd(password.current_password, old_password.hashed_password)
            new_hashed = get_psswd_hash(password.new_password)
            self.repo.update_user_password(password.id, new_hashed)
        except DatabaseError as e:
            raise PasswordUpdateError("Failed to update user's password.") from e
    
        return password.id
        

    def change_email(
          self, 
          mail_data: ChangeEmailModel
    ):
        try:
            if self.repo.email_exists(mail_data.new_mail):
                raise EmailAlreadyExists()
            
            fetched_password = self.repo.fetch_user_password(mail_data.id)
            verify_psswd(mail_data.password, fetched_password.hashed_password)
            
            fetched_email = self.repo.fetch_user_email(mail_data.id)
            self.compare_emails(mail_data.current_mail, fetched_email.email)
            self.repo.update_user_email(mail_data.id, mail_data.new_mail)
        except DatabaseError as e:
            raise EmailUpdateError("Failed to update user's email.") from e

        return mail_data.id
    
    
    def compare_emails(self, email1: str, email2: str) -> bool:
        """
        Compare two email addresses in a normalized way.
        - Strips surrounding whitespace
        - Compares case-insensitively
        """
        if email1 is None or email2 is None:
            return False

        normalized_1 = email1.strip().lower()
        normalized_2 = email2.strip().lower()

        if not normalized_1 == normalized_2:
            raise WrongEmailError("Invalid user password.")

        return normalized_1 == normalized_2
        