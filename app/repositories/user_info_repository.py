from app.models.user_models import UserInfoModel
from app.db.queries.user_queries import INSERT_USER_INFO, CHECK_FOR_PERSONAL_INFO
from app.exceptions.exceptions import *
import sqlite3
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class UserInfoRepository():
    def __init__(self, db_conn):
        self.db_conn = db_conn

    def fetch_user_info(self, user_id: int) -> UserInfoModel:
        try:
            row = self.db_conn.execute(
                CHECK_FOR_PERSONAL_INFO,
                (user_id,)
            ).fetchone()
        except sqlite3.Error:
            logger.exception("Failed to fetch user data from DB")
            raise DatabaseError("Failed to fetch user information.")
        if row is None:
            return None
        return self.tuple_to_model(row)

    def insert_info_data(self, info: UserInfoModel):
        """Insert User's information for the first time."""
        try:   
            cursor = self.db_conn.execute(
                INSERT_USER_INFO,
                self.to_insert_params(info)
            )
            user_id = cursor.lastrowid
        except sqlite3.Error:
            logger.exception("Failed to insert user into DB")
            raise DatabaseError("Failed to insert user information.")
        return user_id
    

    def update_user_info(self, user_id: int, updates: Dict[str, Any]) -> None:
        allowed_fields = {
            "profession", "age", "experience", "education", 
            "skills", "employment_agency",
            "is_age_p", "is_experience_p", "is_education_p", 
            "is_skills_p", "is_employment_p"
        }

        filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}
        if not filtered_updates:
            return 
    
        set_clause = ", ".join(f"{k} = ?" for k in filtered_updates)
        values = list(filtered_updates.values()) + [user_id]
        
        try:
            cursor = self.db_conn.execute(f"UPDATE personal_info SET {set_clause} WHERE user_id = ?", values)
        except sqlite3.Error:
            logger.exception("Failed to update user info in DB")
            raise DatabaseError("Failed to update user information.")

        return user_id

    @staticmethod
    def to_insert_params(user_info: UserInfoModel) -> tuple:
        return(
            user_info.id,
            user_info.profession,
            user_info.age,
            user_info.experience,
            user_info.education,
            user_info.skills,
            user_info.employment_agency,
            user_info.is_age_p,
            user_info.is_experience_p,
            user_info.is_education_p,
            user_info.is_skills_p,
            user_info.is_employment_p
        )
    
    @staticmethod
    def tuple_to_model(row: tuple) -> UserInfoModel:
        return UserInfoModel(
            id=row[0],
            profession=row[1],
            age=row[2],
            experience=row[3],
            education=row[4],
            skills=row[5],
            employment_agency=row[6],
            is_age_p=row[7],
            is_experience_p=row[8],
            is_education_p=row[9],
            is_skills_p=row[10],
            is_employment_p=row[11],
        )