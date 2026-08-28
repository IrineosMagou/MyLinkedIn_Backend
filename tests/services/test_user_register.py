from app.services.new_user_service import NewUserService
from app.exceptions.credentials_exceptions import *
from app.exceptions.exceptions import *
from app.models.user_credentials_models import *
from app.models.user_models import *
from app.validation.passwd_hash import *
from app.schemas.user_schemas import UserRegistrationSchema
from unittest.mock import Mock
import pytest
import jwt
import io

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"


mock_user_reg = {
    
    "1" : UserRegistrationSchema(
        name="Ozzy",
        surname="Magou",
        email="ozzy@example.com",
        password="before_hash",
        phone="6946814388"
    )

}

class TestUserRegister():
    def test_registration_success(self, monkeypatch, tmp_path):
        mock_repo = Mock()

        mock_repo.email_exists.return_value = False

        monkeypatch.setattr(
            "app.services.new_user_service.get_psswd_hash",
            lambda plain: "faked_hash"
        )

        mock_repo.create.return_value = UserRegistrationModel(
            id=1,
            name="Ozzy",
            surname="Magou",
            email="ozzy@example.com",
            password_hash="fake_hash",
            phone="6946814388",
            is_active=True
        )
        
        service = NewUserService(mock_repo, tmp_path)

        token = service.register_user(mock_user_reg["1"], None)

        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        assert decoded["sub"] == "1"
        assert "exp" in decoded

    def test_email_exists(self, tmp_path):
        mock_repo = Mock()

        mock_repo.email_exists.return_value = True

        service = NewUserService(mock_repo, tmp_path)
        with pytest.raises(EmailAlreadyExists):
            service.register_user(mock_user_reg["1"], None)

    def test_database_error_handling(self, tmp_path):
        mock_repo = Mock()
       
        mock_repo.email_exists.side_effect = DatabaseError("Whatever Error")

        service = NewUserService(mock_repo, tmp_path)

        with pytest.raises(RegisterUserError):
            service.register_user(mock_user_reg["1"], None)

        mock_repo.email_exists.assert_called_once()
        

class TestProfilePicture():

    @pytest.fixture
    def mock_repo(self):
        return Mock()

    @pytest.fixture
    def service(self, mock_repo, tmp_path):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return NewUserService(repo=mock_repo, pictures_dir=tmp_path)
    

    def test_profile_picture_save(self, service, mock_repo, tmp_path):

        mock_repo.fetch_last_insertion_id.return_value = 123

        picture = Mock()
        picture.file = io.BytesIO(b"image-bytes")


        service.profile_picture(picture=picture, user_id=None)

        expected_file = tmp_path / "123.jpg"

        assert expected_file.exists()
        assert expected_file.read_bytes() == b"image-bytes"
        mock_repo.insert_user_picture.assert_called_once()

    def test_database_error_handling(self, service, mock_repo):
        picture = Mock()
        picture.file = io.BytesIO(b"image-bytes")
        mock_repo.fetch_last_insertion_id.side_effect = DatabaseError("Whatever Error")

        with pytest.raises(ProfilePictureSaveError) as exc_info:
            service.profile_picture(picture=picture, user_id=None)

        assert "Failed to save profile picture" in str(exc_info.value)

        mock_repo.fetch_last_insertion_id.assert_called_once()


    def test_no_user_found(self, service, mock_repo):
        picture = Mock()
        picture.file = io.BytesIO(b"image-bytes")
        mock_repo.fetch_last_insertion_id.return_value = None


        with pytest.raises(ProfilePictureSaveError) as exc_info:
            service.profile_picture(picture=picture, user_id=None)

        assert "Failed to save profile picture" in str(exc_info.value)

        mock_repo.fetch_last_insertion_id.assert_called_once()