"""
User Registration Service.

Responsibilities:
- Checks if the email already exists
- Hashes password
- Creates user
- Saves profile picture if provided

This layer contains business logic only and depends on repository
interfaces for data access.
"""

from app.repositories.user_credentials_repository import UserCredentialsRepository
from app.exceptions.exceptions import *
from app.exceptions.credentials_exceptions import *
from app.models.user_models import UserRegistrationModel
from app.schemas.user_schemas import UserRegistrationSchema 
from app.validation.passwd_hash import *
from app.validation.token_val import *
from fastapi import UploadFile
from typing import Optional
from pathlib import Path


class NewUserService():
    def __init__(self, repo: UserCredentialsRepository, pictures_dir: Path):
        self.repo = repo
        self.pictures_dir = pictures_dir

    def register_user(
            self, 
            new_user_data: UserRegistrationSchema, 
            picture: Optional[UploadFile]
    ) -> str:
        
        """Check if the email is already registered, inserts the data into the db and
        creates a JWT to return to the user"""  
        
        try:

            if self.repo.email_exists(new_user_data.email):
                raise EmailAlreadyExists()
        except DatabaseError as e:
            raise RegisterUserError("Failed to register user.") from e
        
        
        user = UserRegistrationModel(
            id=None,
            name=new_user_data.name,
            surname=new_user_data.surname,
            email=new_user_data.email,
            password_hash=get_psswd_hash(new_user_data.password),
            phone=new_user_data.phone,
            is_active=True,
        )

        try:
            user_model = self.repo.create(user)
        except DatabaseError as e:
            raise RegisterUserError("Failed to register user.") from e
        if picture:
                self.profile_picture(picture, user_model.id)
                
        return create_access_token(
            data={"sub": str(user_model.id), "scopes": ["user"]},
            expires_delta=timedelta(minutes=50),
        )
            

    def profile_picture(self, picture: UploadFile, user_id: Optional[int] = None):
        try:
            # 1. Ensure Directory
            self.pictures_dir.mkdir(parents=True, exist_ok=True)
    
            # 2. Identify User
            target_id = user_id or self.repo.fetch_last_insertion_id()
            if not target_id:
                raise ValueError("No user found to associate the picture with")
    
            # 3. Save File
            pic_name = f"{target_id}.jpg"
            full_path = self.pictures_dir / pic_name
            
            with full_path.open("wb") as buffer:
                buffer.write(picture.file.read())
    
            # 4. Update DB if it was a new registration
            if user_id is None:
                db_path = full_path.as_posix()
                self.repo.insert_user_picture(target_id, db_path)
    
        except (ValueError, DatabaseError, OSError) as e:
            # Catch specific known errors and wrap them
            raise ProfilePictureSaveError(f"Failed to save profile picture: {str(e)}") from e
        except Exception as e:
            # Catch-all for unexpected stuff
            raise ProfilePictureSaveError("An unexpected error occurred") from e
        