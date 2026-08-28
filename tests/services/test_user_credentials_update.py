from app.services.credential_updates_service import ChangesCredentialsService
from app.exceptions.exceptions import *
from app.models.user_credentials_models import *
from app.exceptions.credentials_exceptions import *
import pytest
from unittest.mock  import Mock

mock_password_change = ChangePasswordModel(
    id=123,
    new_password="fake_new",
    current_password="fake_current"
)

mock_email_change = ChangeEmailModel (
    id=123,
    current_mail="current@fake.com",
    new_mail="new@fake.com",
    password="fake_current"
)

class TestPasswordChange():

    @pytest.fixture
    def mock_repo(self):
        return Mock()

    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return ChangesCredentialsService(repo=mock_repo)
    

    def test_password_change(self, service, mock_repo, monkeypatch):
        mock_repo.fetch_user_password.return_value = FetchedPasswordModel(hashed_password="fake_hash")

        monkeypatch.setattr(
            "app.services.credential_updates_service.verify_psswd",
            lambda plain, hashed : True
        )

        monkeypatch.setattr(
            "app.services.credential_updates_service.get_psswd_hash",
            lambda plain: "new_faked_hash"
        )

        user_id = service.change_password(mock_password_change)

        assert user_id == 123


        mock_repo.update_user_password.assert_called_once()
        args, kwargs = mock_repo.update_user_password.call_args
        assert args[0] == 123
        assert args[1] == "new_faked_hash"


    def test_database_error_handling(self, service, mock_repo):
       
        mock_repo.fetch_user_password.side_effect = DatabaseError("Whatever Error")


        with pytest.raises(PasswordUpdateError):
            service.change_password(mock_password_change)

        mock_repo.fetch_user_password.assert_called_once()


class TestUsernameChange():
    @pytest.fixture
    def mock_repo(self):
        return Mock()

    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return ChangesCredentialsService(repo=mock_repo)
    
    def test_username_change(self, service, mock_repo, monkeypatch):
        mock_repo.email_exists.return_value = False
        mock_repo.fetch_user_email.return_value = FetchedEmailModel(email="current@fake.com")
        mock_repo.fetch_user_password.return_value = FetchedPasswordModel(hashed_password="fake_hash")

        monkeypatch.setattr(
            "app.services.credential_updates_service.verify_psswd",
            lambda plain, hashed : True
        )
        # Patch the METHOD on the CLASS
        monkeypatch.setattr(
            "app.services.credential_updates_service.ChangesCredentialsService.compare_emails",
            lambda self, current, fetched: True  # Note: lambda needs 'self' as first arg!
        )

        user_id = service.change_email(mock_email_change)

        assert user_id == 123

        mock_repo.update_user_email.assert_called_once()



    def test_database_error_handling(self, service, mock_repo, monkeypatch):
        mock_repo.email_exists.return_value = False
        mock_repo.fetch_user_password.return_value = FetchedPasswordModel(hashed_password="fake_hash")

        monkeypatch.setattr(
            "app.services.credential_updates_service.verify_psswd",
            lambda plain, hashed : True
        )
        mock_repo.fetch_user_email.side_effect = DatabaseError("Whatever Error")
        
        with pytest.raises(EmailUpdateError):
            service.change_email(mock_email_change)

        mock_repo.fetch_user_email.assert_called_once()


    def test_email_exists(self, service, mock_repo):
        mock_repo.email_exists.return_value = True

        with pytest.raises(EmailAlreadyExists):
            service.change_email(mock_email_change)

        mock_repo.email_exists.assert_called_once()



    def test_comapre_emails(self, service):

        with pytest.raises(WrongEmailError):
            service.compare_emails("same@here.com", "same@there.com")

        

