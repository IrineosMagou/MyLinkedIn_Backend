"""
User Information Service.

Responsibilities:
- Saves, Updates and Fetches User's Personal Information

This layer contains business logic only and depends on repository
interfaces for data access.
"""


from app.repositories.user_info_repository import UserInfoRepository
from app.models.user_models import UserInfoModel
from app.exceptions.exceptions import *

class UserInformationService():
    def __init__(self, repo: UserInfoRepository):
        self.repo = repo
    
    def save_user_info(self , info: UserInfoModel) -> int:
        try:
            user_id = self.repo.insert_info_data(info)
        except DatabaseError as e:
            raise UserInfoSaveError("Failed to insert user information.") from e
        
        return user_id

    
    def update_user_info(self, user_id: int, updates: UserInfoModel) -> int:
        try:
            user_return_id = self.repo.update_user_info(user_id, updates)
        except DatabaseError as e:
            raise UserInfoSaveError("Failed to update user information.") from e
            
        return user_return_id


    def get_user_info(self, user_id: int) -> UserInfoModel:
        try:
            user_info = self.repo.fetch_user_info(user_id)
        except DatabaseError as e:
            raise FetchUserInfoError("Failed to fetch user information.") from e
        
        if not user_info:
                raise NoUserinformationError("No Information for this User.")
        
        return user_info