
from app.exceptions.exceptions import DatabaseError
from app.db.queries.user_queries import *
import aiosqlite
import logging
from app.models.user_credentials_models import FetchedPasswordModel, FetchedEmailModel
from app.models.user_models import UserRegistrationModel
from app.models.user_models import UserAuthDataModel
from app.db.queries.user_queries import *

logger = logging.getLogger(__name__)

class UserCredentialsRepository():
    def __init__(self, db_conn):
        self.db_conn = db_conn

    async def email_exists(self, email: str) -> bool:
        """Checks if the email of the new user exists."""
        try:
            row = await self.db_conn.execute(
                "SELECT 1 FROM users WHERE email = ? ",
                (email,)
            ).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to insert user in DB")
            raise DatabaseError("Could not insert user in DB.")
        
        return row is not None
    
    async def create(self, user: UserRegistrationModel) -> UserRegistrationModel:
        """Inserts the new user data into the database."""
        try:
            cursor = await self.db_conn.execute(
                CREATE_USER_QUERY, self.to_insert_params(user)
            )
            user.id = cursor.lastrowid
        except aiosqlite.Error:
            logger.exception("Failed to insert user in DB")
            raise DatabaseError("Could not insert user in DB.")
        
        return user
    
    async def insert_user_picture(self, user_id: int, path: str):
        try:
            cursor = await self.db_conn.execute(
                INSERT_PICTURE_QUERY,
                (user_id, path)
            )
        except aiosqlite.Error:
            logger.exception("Failed to insert picture in DB.")
            raise DatabaseError("Could not insert picture in DB.")
        
        return user_id

    async def fetch_user_for_auth(self, email: str) -> UserAuthDataModel | None:
        """Fetch and return user's data for credentials comparison."""
        try:    
            result = await self.db_conn.execute(
                SIGN_IN_CHECK_QUERY,
                (email,)
            ).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to fetch authentication data from DB.")
            raise DatabaseError("Could not fetch authentication data from DB.")
        
        if not result:
            return None

        return UserAuthDataModel(
            email=result[0],
            password_hash=result[1],
            id=result[2],
            is_admin=bool(result[3]),
        )

    async def fetch_user_password(self, user_id: int) -> FetchedPasswordModel:
        try:
            result = await self.db_conn.execute(GET_PASSWORD_QUERY, (user_id,)).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to fetch user's password from DB")
            raise DatabaseError("Could not fetch user's password.")
        
        return FetchedPasswordModel(
            hashed_password = result[0]
        )
    
    async def update_user_password(self, user_id: int, new_password: str) -> int:
        try:
            cursor = await self.db_conn.execute(CHANGE_PASSWORD_QUERY, (new_password, user_id))
        except aiosqlite.Error:
            logger.exception("Failed to update user's password from DB")
            raise DatabaseError("Could not update user's password.")

    async def fetch_user_email(self, user_id: int) -> FetchedEmailModel:
        try:
            result = await self.db_conn.execute(GET_EMAIL_QUERY, (user_id,)).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to fetch user's email from DB")
            raise DatabaseError("Could not fetch user's email.")
        
        return FetchedEmailModel(
            email = result[0]
        )
    
    async def update_user_email(self, user_id: int, new_email: str) -> int:
        try:
            cursor = await self.db_conn.execute(CHANGE_EMAIL_QUERY, (new_email, user_id))
        except aiosqlite.Error:
            logger.exception("Failed to update user's email from DB")
            raise DatabaseError("Could not update user's email.")

    async def fetch_last_insertion_id(self) -> int:
        try:
            user = await self.db_conn.execute("SELECT last_insert_rowid()").fetchone()
                
        except aiosqlite.Error:
            logger.exception("Failed to fetch last insertion id")
            raise DatabaseError("Could not fetch last insertion id.")
        
        return user[0]

    @staticmethod
    def to_insert_params(user: UserRegistrationModel) -> tuple:
       return (
           user.name,
           user.surname,
           user.email,
           user.password_hash,
           user.phone,
           user.is_active,
       )

    @staticmethod
    def from_db_row(row: tuple) -> UserRegistrationModel:
       return UserRegistrationModel(
           id=row[0],
           name=row[1],
           surname=row[2],
           password_hash=row[3],
           email=row[4],
           phone=row[5],
           is_active=row[6],
       )