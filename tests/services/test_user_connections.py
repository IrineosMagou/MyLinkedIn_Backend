from app.services.user_search_service import UserSearchService
from app.services.connections_service import ConnectionsService
from app.exceptions.credentials_exceptions import *
from app.exceptions.exceptions import *
from app.models.user_search_models import *
from app.models.connections_models import NewRequestInfoModel, RequestResponseModel
from app.validation.passwd_hash import *
from unittest.mock import Mock
import pytest

mock_search_result = [
    FetchUserSearchModel(**data) for data in # ** is the dictionary unpacking
    [
    {
      "id": 14,
      "first_name": "Bill",
      "last_name": "Shaw",
      "profession": "Software Developer",
      "avatar"  : "/pictures/108.jpg"
    },
    {
      "id": 15,
      "first_name": "Philip",
      "last_name": "Hernandez",
      "profession": "Software Developer",
      "avatar"  : "/pictures/108.jpg"

    },
    {
      "id": 69,
      "first_name": "Donna",
      "last_name": "Rodriguez",
      "profession": "Software Developer",
      "avatar"  : "/pictures/108.jpg"

    },
    {
      "id": 85,
      "first_name": "Blake",
      "last_name": "Norman",
      "profession": "Software Developer",
      "avatar"  : "/pictures/108.jpg"

    }
  ]
    ]

mock_connected_full_view = UserFullViewModel(
    id= 96,
    first_name= "Kimberly",
    last_name= "Evans",
    email= "ywalter@example.net",
    phone= "(978)235-8254",
    avatar= "/pictures/96.jpg",
    profession= "Quality Assurance Tester",
    employment_agency= "Roberts, Mcdaniel and Christensen",
    age= None,
    experience= None,
    education= "National University of Singapore (NUS)",
    skills= "Critical Thinking, Teamwork, Leadership, Project Management, Social Media Management"
  
)

mock_not_connected_full_view = NotConnectedUserFullViewModel(
    id= 96,
    first_name= "Kimberly",
    last_name= "Evans",
    email= "ywalter@example.net",
    phone= "(978)235-8254",
    avatar= "/pictures/96.jpg",
    profession= "Quality Assurance Tester",
    employment_agency= "Roberts, Mcdaniel and Christensen",
    age= 67,
    experience= "7 years",
    education= "National University of Singapore (NUS)",
    skills= "Critical Thinking, Teamwork, Leadership, Project Management, Social Media Management",
    is_age_p= True,
    is_experience_p = True,
    is_education_p = False,
    is_skills_p = False,
    is_employment_p= False

)

class TestUserSearch():

    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return UserSearchService(repo=mock_repo)
    
    def test_sucessfull_search(self, mock_repo, service):
        mock_repo.fetch_searched_users.return_value = mock_search_result
        search_result = service.search_user("Software")
        # print(f"DEBUG: Type of first item: {type(search_result[0])}")

        assert all(isinstance(user, FetchUserSearchModel) for user in search_result)
        assert len(search_result) == len(mock_search_result)



    def test_no_search_results(self, mock_repo, service):
        mock_repo.fetch_searched_users.return_value = None # None here could also be []

        with pytest.raises(NoSearchResult):
            service.search_user("Software")

        mock_repo.fetch_searched_users.assert_called_once()



    def test_database_error_handling(self, mock_repo, service):
        mock_repo.fetch_searched_users.side_effect = DatabaseError("Whatever Error")

        with pytest.raises(SearchForUsersFailed):
            service.search_user("Software")

        mock_repo.fetch_searched_users.assert_called_once()

class TestUserFullView():

    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return UserSearchService(repo=mock_repo)
    
    def test_connected_user_full_view(self, mock_repo, service):

        mock_repo.is_user_connected.return_value = True
        mock_repo.connected_user_info.return_value = mock_connected_full_view

        user_view = service.user_full_view(users=ConnectionStatusUsers(1,12) )

        assert user_view == mock_connected_full_view

    def test_not_connected_user_full_view(self, mock_repo, service):

        mock_repo.is_user_connected.return_value = False
        mock_repo.not_connected_user_info.return_value = mock_not_connected_full_view
        
        user_view = service.user_full_view(users=ConnectionStatusUsers(1,12) )

        assert user_view == mock_connected_full_view

    def test_database_error_handling(self, mock_repo, service):
        mock_repo.is_user_connected.side_effect = DatabaseError("Whatever Error")

        with pytest.raises(InternalError):
            service.user_full_view(users=ConnectionStatusUsers(1,12))

        mock_repo.is_user_connected.assert_called_once()

class TestUserConnections():
    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return ConnectionsService(repo=mock_repo)
    
    def test_get_user_connections(self, mock_repo, service):
        mock_repo.fetch_user_connections.return_value = mock_search_result

        connections = service.connections_of_user(15)

        assert connections == mock_search_result

    def test_database_error_handling(self, mock_repo, service):
        mock_repo.fetch_user_connections.side_effect = DatabaseError("Whatever Error")

        with pytest.raises(InternalError):
            service.connections_of_user(15)

        mock_repo.fetch_user_connections.assert_called_once()

class TestConnetionRequests():
    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return ConnectionsService(repo=mock_repo)
    
    def test_succesfull_request(self, mock_repo, service, monkeypatch):
        mock_repo.insert_connection_request.return_value = 145

        monkeypatch.setattr(
            "app.services.connections_service.ConnectionsService.connection_exists_check",            
            lambda self, id_first, id_second: None
        )

        request_id = service.connection_request(request_info = NewRequestInfoModel (
            sender_id=15, receiver_id=5
        ))

        assert request_id == 145

    def test_same_receiver_sender(self, service):

        with pytest.raises(InvalidUserConnectionRequest):
            service.connection_request(request_info = NewRequestInfoModel (
            sender_id=15, receiver_id=15
            ))
        

    def test_database_error_handling(self, mock_repo, service, monkeypatch):
        mock_repo.insert_connection_request.side_effect = DatabaseError("Whatever Error")
        monkeypatch.setattr(
            "app.services.connections_service.ConnectionsService.connection_exists_check",            
            lambda self, id_first, id_second: None
        )
        with pytest.raises(InternalError):
            service.connection_request(request_info = NewRequestInfoModel (
            sender_id=15, receiver_id=5
        ))
        mock_repo.insert_connection_request.assert_called_once()
    

class TestConnectionRequestResponse():
    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return ConnectionsService(repo=mock_repo)
    
    def test_request_acceptance(self, mock_repo, service):
        mock_repo.accept_connection_request.return_value = 145
        # mock_repo.reject_conection_request.return_value = 145

        request_id = service.connection_request_response(response_info = RequestResponseModel (
             receiver_id=5, sender_id=15, action='Accept'
        ))

        assert request_id == 145

    def test_request_rejection(self, mock_repo, service):
        mock_repo.reject_connection_request.return_value = 145

        request_id = service.connection_request_response(response_info = RequestResponseModel (
             receiver_id=5, sender_id=15, action='Reject'
        ))

        assert request_id == 145

    def test_request_not_exist(self, mock_repo, service):
        mock_repo.accept_connection_request.return_value = None
        
        with pytest.raises(InvalidUserConnectionRequest):
            service.connection_request_response(response_info = RequestResponseModel (
            sender_id=15, receiver_id=5, action='Accept'
        ))
        mock_repo.accept_connection_request.assert_called_once()


    def test_request_not_exist_reject(self, mock_repo, service):
        mock_repo.reject_connection_request.return_value = None
        
        with pytest.raises(InvalidUserConnectionRequest):
            service.connection_request_response(response_info = RequestResponseModel (
            sender_id=15, receiver_id=5, action='Reject'
        ))
        mock_repo.reject_connection_request.assert_called_once()

    def test_database_error_handling(self, mock_repo, service, monkeypatch):
        mock_repo.accept_connection_request.side_effect = DatabaseError("Whatever Error")

        
        with pytest.raises(InternalError):
            service.connection_request_response(response_info = RequestResponseModel (
            sender_id=15, receiver_id=5, action='Accept'
        ))
        mock_repo.accept_connection_request.assert_called_once()