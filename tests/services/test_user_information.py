from app.services.user_info_service import UserInformationService
from app.exceptions.credentials_exceptions import *
from app.models.user_models import UserInfoModel
from app.exceptions.exceptions import *
from unittest.mock import Mock
import pytest


mock_user_info={

    "1": UserInfoModel(
        id=1,
        profession="Boss Cat",
        age= 5,
        experience="Gyzi Stairs",
        is_age_p= False,
        is_experience_p= True
    )

}


class TestUserInformationInsert():
    @pytest.fixture
    def mock_repo(self):
        return Mock()

    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return UserInformationService(repo=mock_repo)
    
    def test_data_insertion_success(self, mock_repo, service):

        mock_repo.insert_info_data.return_value = 123
        user_id = service.save_user_info(mock_repo)

        assert user_id == 123

    def test_get_user_info(self, mock_repo, service):
        mock_repo.fetch_user_info.return_value = mock_user_info["1"]

        user_data = service.get_user_info(124)

        assert user_data == mock_user_info["1"]

        
    def test_user_with_no_info(self, mock_repo, service):
        mock_repo.fetch_user_info.return_value = None

        with pytest.raises(NoUserinformationError):
            service.get_user_info(124)

        mock_repo.fetch_user_info.assert_called_once()
        

    def test_database_error_handling(self, service, mock_repo):
        
        mock_repo.insert_info_data.side_effect = DatabaseError("WhateverError")

        with pytest.raises(UserInfoSaveError):
            service.save_user_info(mock_user_info["1"])

        mock_repo.insert_info_data.assert_called_once()

class TestUserInformationUpdate():
    
    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return UserInformationService(repo=mock_repo)

## Tsiakkare to touto. Epeidi to user_id piennoerkete xoris logo. pou to request- sto service - sto repository tzai pisw
    def test_data_update_success(self, mock_repo, service):

        mock_repo.update_user_info.return_value = 123

        user_id = service.update_user_info(1, mock_user_info["1"])

        assert user_id == 123

    def test_database_error_handling(self, service, mock_repo):
        
        mock_repo.update_user_info.side_effect = DatabaseError("WhateverError")

        with pytest.raises(UserInfoSaveError):
            service.update_user_info(1, mock_user_info["1"])

        mock_repo.update_user_info.assert_called_once()


class TestGetUserInformation():
    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return UserInformationService(repo=mock_repo)
    
    def test_get_user_info(self, mock_repo, service):
        mock_repo.fetch_user_info.return_value = mock_user_info["1"]

        user_info = service.get_user_info(123)

        assert user_info == mock_user_info["1"]


    def test_database_error_handling(self, service, mock_repo):
        
        mock_repo.fetch_user_info.side_effect = DatabaseError("WhateverError")

        with pytest.raises(FetchUserInfoError):
            service.get_user_info(123)

        mock_repo.fetch_user_info.assert_called_once()