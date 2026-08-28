from app.models.user_search_models import *
from app.db.queries.user_queries import *
from app.exceptions.exceptions import DatabaseError
import sqlite3
import logging


logger = logging.getLogger(__name__)


class UserSearchRepositorty():
    def __init__(self, db_conn):
        self.db_conn = db_conn

    def fetch_searched_users(self, pattern: str):
        try:
            results = self.db_conn.execute(SEARCH_USERS, (pattern, pattern, pattern)).fetchall()
        except sqlite3.Error:
            logger.exception("Failed to fetch search results")
            raise DatabaseError("Could not fetch search results.")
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

    def not_connected_user_info(self, user_id: int)-> NotConnectedUserFullViewModel:
        try:
            result = self.db_conn.execute(NOT_CONNECTED_USER_FULL_VIEW, 
                                  (user_id,)).fetchone()
        except sqlite3.Error:
            logger.exception("Failed to fetch full user information")
            raise DatabaseError("Could not fetch full user information.")
        return self._tuple_to_model_not_connected(result)
    


    def connected_user_info(self, user_id: int)-> UserFullViewModel:
        try:
            result = self.db_conn.execute(CONNECTED_USER_FULL_VIEW, 
                                  (user_id,)).fetchone()
        except sqlite3.Error:
            logger.exception("Failed to fetch full user information")
            raise DatabaseError("Could not fetch full user information.")
        return self._tuple_to_model_connected(result)

    @staticmethod
    def _tuple_to_model_not_connected(row: tuple) -> NotConnectedUserFullViewModel:
        return NotConnectedUserFullViewModel(
            id= row[0] ,
            first_name= row[1],
            last_name= row[2],
            email= row[3],
            phone= row[4],
            age= row[5],
            profession= row[6],
            employment_agency= row[7],
            experience= row[8],
            education= row[9],
            skills= row[10],
            avatar= row[11],
            is_age_p= row[12],
            is_experience_p = row[13],
            is_education_p = row[14],
            is_skills_p = row[15],
            is_employment_p= row[16]
        )
    
    @staticmethod
    def _tuple_to_model_connected(row: tuple) -> UserFullViewModel:
        return UserFullViewModel(
            id= row[0],
            first_name= row[1],
            last_name= row[2],
            email= row[3],
            phone= row[4],
            age= row[5],
            profession= row[6],
            employment_agency= row[7],
            experience= row[8],
            education= row[9],
            skills= row[10],
            avatar= row[11]
        )
    
    def is_user_connected(self, users_id: ConnectionStatusUsers):
        try:
            row = self.db_conn.execute(
                    IS_USER_CONNECTED, 
                    (users_id.user_id, users_id.search_user_id,
                    users_id.user_id, users_id.search_user_id,)).fetchone()
                
        except sqlite3.Error:
            logger.exception("Failed to fetch if users are connected")
            raise DatabaseError("Could not fetch if users are connected.")
        return row is not None
    

    