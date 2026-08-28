from app.services.sign_in_service import SignInService
from app.exceptions.credentials_exceptions import *
from app.exceptions.exceptions import *
from app.models.user_credentials_models import *
from app.models.user_models import *
from app.validation.passwd_hash import *
from unittest.mock import Mock
import pytest
import jwt


SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"


mock_sign_in_dict = {
    "1" : CredentialsCheckModel(
    email= "test@mail.com",
    password= "string",
    ),
    "2":CredentialsCheckModel(
    email= "doesntexist@mail.com",
    password= "doesn'tmatter",
    ),
}

mock_users_dict = {

    "ozzy@mail.com": UserAuthDataModel(
        email = "ozzy@mail.com",
        password_hash="",
        id=2,
        is_admin= False
    ),

    "test@mail.com": UserAuthDataModel(
        email = "test@mail.com",
        password_hash="$2b$12$yX51TMjzDHVLT1mcb3gYDOi7tGKa9iCLKnMXLPt.1pGQxONxrU8gG",
        id=1,
        is_admin= False
    )
}

class TestUserLogin():

    def test_login_success(self, monkeypatch):
        mock_repo = Mock()

        mock_repo.fetch_user_for_auth.return_value = UserAuthDataModel(
            email="test@mail.com",
            password_hash="fake_hash",
            id=1,
            is_admin=False
        )

        monkeypatch.setattr(
            "app.services.sign_in_service.verify_psswd",
            lambda plain, hashed: True
        )
        
        service = SignInService(mock_repo)

        token = service.check_credentials(
            CredentialsCheckModel(
                email="test@mail.com",
                password="whatever"
            )
        )

        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        assert decoded["sub"] == "1"
        assert "exp" in decoded


    def test_user_not_found(self):
        mock_repo = Mock()
        mock_repo.fetch_user_for_auth.return_value = None


        service = SignInService(mock_repo)

        with pytest.raises(InvalidUsernameError):
            service.check_credentials(mock_sign_in_dict["2"])    
        
        mock_repo.fetch_user_for_auth.assert_called_once_with("doesntexist@mail.com")


    def test_wrong_password(self, monkeypatch):
        mock_repo = Mock()
        mock_repo.fetch_user_for_auth.return_value = UserAuthDataModel(
            email="test@mail.com",
            password_hash="fake_hash",
            id=1,
            is_admin=False
        )

        def fake_verify(plain, hashed):
            raise InvalidPasswordError("Incorrect password")

        monkeypatch.setattr(
            "app.services.sign_in_service.verify_psswd",
            fake_verify
        )

        service = SignInService(mock_repo)

        with pytest.raises(InvalidPasswordError):
            service.check_credentials(mock_sign_in_dict["1"])
            
            
    def test_database_error_handling(self):
        mock_repo = Mock()
       
        mock_repo.fetch_user_for_auth.side_effect = DatabaseError("Whatever Error")

        service = SignInService(mock_repo)

        with pytest.raises(LogInUserError):
            service.check_credentials(mock_sign_in_dict["1"])

        mock_repo.fetch_user_for_auth.assert_called_once()





    