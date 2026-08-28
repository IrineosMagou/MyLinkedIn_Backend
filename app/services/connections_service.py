from app.repositories.connections_repository import UserConnectionsRepository
from app.models.connections_models import NewRequestInfoModel, RequestResponseModel
from app.models.user_search_models import FetchUserSearchModel
from app.exceptions.exceptions import *
from datetime import datetime



class ConnectionsService():
    def __init__(self , repo: UserConnectionsRepository):
        self.repo = repo

    def connections_of_user(
            self,
            user_id: int
    )-> list[FetchUserSearchModel]:
        try:
            connections = self.repo.fetch_user_connections(user_id)
        except DatabaseError as e:
            raise InternalError("Failed to fetch connections.") from e
        if not connections:
            raise NoUserConnections()
        return connections

    def connection_request(
            self ,
            request_info: NewRequestInfoModel
    )-> int:
        
        self.connection_exists_check(request_info.sender_id, request_info.receiver_id)
        ts = datetime.utcnow()
        try:
            request_id = self.repo.insert_connection_request(request_info, ts)
        except DatabaseError as e:
            raise InternalError("Insert Request Error.") from e
        return request_id


    def connection_request_response(
            self,
            response_info: RequestResponseModel
    )-> int:
        ts = datetime.utcnow()
        try:
            if response_info.action =='Accept':
                request_id =  self.repo.accept_connection_request(response_info.sender_id, response_info.receiver_id, ts)
            else:
                request_id =  self.repo.reject_connection_request(response_info.sender_id, response_info.receiver_id, ts)
            if not request_id:
                raise InvalidUserConnectionRequest("Request does not exists.")
        except DatabaseError as e:
            raise InternalError("Insert Request Error.") from e

        return request_id


    def connection_exists_check(
            self, 
            sender_id: int,
            receiver_id: int
    )-> bool:
        
        if receiver_id == sender_id:
            raise InvalidUserConnectionRequest()

        try:
            exists = self.repo.connection_exists(sender_id, receiver_id)
        except DatabaseError as e:
            raise InternalError("Insert Request Error.") from e
        
        if exists:
            raise ConnectionExistsError()


    