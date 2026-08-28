from app.exceptions.exceptions import *
from app.db.queries.user_queries import NEW_CONNECTION_REQUEST, ACCEPT_REQUEST, DECLINE_REQUEST, CHECK_CONNECTION_EXIST, GET_USER_CONNECTIONS
from app.models.connections_models import NewRequestInfoModel
from app.models.user_search_models import FetchUserSearchModel

import aiosqlite
import logging


logger = logging.getLogger(__name__)


class UserConnectionsRepository():
    def __init__(self, db_conn):
        self.db_conn = db_conn

    async def insert_connection_request(self, request: NewRequestInfoModel, timestamp: str)-> int:
        try:
            request_id = await self.db_conn.execute(
                        NEW_CONNECTION_REQUEST, 
                        (request.sender_id, request.receiver_id, timestamp)
                        ).lastrowid
        except aiosqlite.Error:
            logger.exception("Failed to insert connection request.")
            raise DatabaseError("Could not insert connection request.")
        
        return request_id
        
    async def accept_connection_request(self, sender: int, receiver: int, timestamp: str):
        try:
            cursor = await self.db_conn.execute(
                            ACCEPT_REQUEST, 
                            (timestamp, sender, receiver))
            
            updated = cursor.fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to insert request acceptance.")
            raise DatabaseError("Could not insert request acceptance.")
        return updated[0] if updated else None

    async def reject_connection_request(self, sender: int, receiver: int, timestamp: str):
        try:
            cursor = await self.db_conn.execute(
                            DECLINE_REQUEST, 
                            (timestamp, sender, receiver))
            
            updated = cursor.fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to insert request rejection.")
            raise DatabaseError("Could not insert request rejection.")
        return updated[0] if updated else None

    async def connection_exists(self, sender: int, receiver: int) -> bool:
        """Checks if the connection between the users exists."""
        try:
            row = await self.db_conn.execute(
                CHECK_CONNECTION_EXIST,
                (sender, receiver, sender, receiver)
            ).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to fetch connection")
            raise DatabaseError("Could not fetch connection.")
        
        return row is not None
    

    async def fetch_user_connections(self, user_id: int)-> list[FetchUserSearchModel]:
        try:
            results = await self.db_conn.execute(
                        GET_USER_CONNECTIONS, (user_id, user_id)).fetchall()
        except aiosqlite.Error:
            logger.exception("Failed to fetch user connections")
            raise DatabaseError("Could not fetch user connections.")
        return [
                  self._tuple_to_model(row)
                  for row in results
              ]
    
    @staticmethod
    def _tuple_to_model(row: tuple) -> FetchUserSearchModel:
        return FetchUserSearchModel(
            id= row[0] ,
            first_name= row[1],
            last_name= row[2],
            profession= row[3],
            avatar= row[4],
        )