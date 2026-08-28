"""

Regarding the private fields:
The default value for the app is private. Any Personal Info that is not
completed from the user, it will taken as private, hence send nothing in
for that field in the response.

"""

from dataclasses import asdict
from app.repositories.user_search_repository import *
from app.exceptions.credentials_exceptions import *
from app.models.user_search_models import *
from app.exceptions.exceptions import *


class UserSearchService():
    def __init__(self, repo: UserSearchRepositorty):
        self.repo = repo
    
    def search_user(
            self, 
            profess: str,
    )-> list[FetchUserSearchModel]:
        pattern = f"%{profess.strip()}%"
        try:
            users = self.repo.fetch_searched_users(pattern)
            if not users:
                raise NoSearchResult("Nothing Was Found.")
        except DatabaseError as e:
            raise SearchForUsersFailed("Failed to Search for user") from e
        return users
        
    def user_full_view(
        self,
        users: ConnectionStatusUsers,
    ) -> UserFullViewModel:

        try:
            if self.repo.is_user_connected(users):
                try:
                    info = self.repo.connected_user_info(users.search_user_id)
                except DatabaseError as e:
                    raise InternalError("Failed to find connection status.") from e
                return info

            info = self.repo.not_connected_user_info(users.search_user_id)

            visible = asdict(info)

            FIELD_FLAG_MAP = {
            "age": "is_age_p",
            "experience": "is_experience_p",
            "education": "is_education_p",
            "skills": "is_skills_p",
            "employment_agency": "is_employment_p",
            }

            for field, flag in FIELD_FLAG_MAP.items():
                if getattr(info, flag):
                    visible[field] = None
     
            final_data = {
                key: value for key, value in visible.items() 
                if not key.startswith("is_")
            }
            final_model = UserFullViewModel(**final_data)

        except DatabaseError as e:
            raise InternalError("Failed to find connection status.") from e
        
        return final_model



            