"""
Input-Output Schemas for User Endpoints.

These schemas represent what the API receives/sends, 
not what the service needs.

"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from fastapi import Form
from enum import Enum
from datetime import datetime
from fastapi.responses import FileResponse


class UserRegistrationSchema(BaseModel):
    name: str
    surname: str
    email: EmailStr
    password: str
    phone: str

    @classmethod
    def as_form(
        cls,
        name: str = Form(...),
        surname: str = Form(...),
        email: EmailStr = Form(...),
        password: str = Form(...),
        phone: str = Form(...)
    ):
        return cls(
            name=name,
            surname=surname,
            email=email,
            password=password,
            phone=phone
        )

class ConnectionHandleSchema(BaseModel):
    sender_id : int
    action    : str
    
class TokenSchema(BaseModel):
    access_token: str
    token_type: str

class TokenDataSchema(BaseModel):
    id: int
    scopes: list[str] = []

class UserInformationSchema(BaseModel):
    profession: str
    age : Optional[int]  = None
    experience : Optional[str] = None
    education : Optional[str] = None
    skills : Optional[str] = None
    employment_agency : Optional[str] = None
    is_age_p: bool = False
    is_experience_p: bool = False
    is_education_p: bool = False
    is_skills_p: bool = False
    is_employment_p: bool = False

class UserInformationUpdateSchema(BaseModel):
    profession: Optional[str] = None
    age: Optional[int] = None
    experience: Optional[str] = None
    education: Optional[str] = None
    skills: Optional[str] = None
    employment_agency: Optional[str] = None
    is_age_p: Optional[bool] = False
    is_experience_p: Optional[bool] = False
    is_education_p: Optional[bool] = False
    is_skills_p: Optional[bool] = False
    is_employment_p: Optional[bool] = False



class ChangeMailSchema(BaseModel):
    current_mail: EmailStr
    new_mail : EmailStr
    password: str

class ChangePasswordSchema(BaseModel):
    new: str
    current : str
    
class UserSearchSchema(BaseModel):
    query : str

class UserSearchResponse(BaseModel):
    id : int 
    name : str
    email : EmailStr
    phone : str
    avatar: str
    age: Optional[int] = None
    experience: Optional[str] = None
    education: Optional[str] = None
    skills: Optional[str] = None

class UserId(BaseModel):
    user_id:int

#============ARTICLES
    
class ArticleResponse(BaseModel):
    id   : int
    name : str
    surname: str
    profess : str
    art_id : int
    title: str
    uploader : int
    isInterest : Optional[bool] = None

class FriendInterestArticle(BaseModel): #If i use article : ArticleResponse , after teh query it expects data(dictionary) and another input(friend_id)
    id   : int
    name : str
    surname: str
    profess : str
    art_id : int
    title: str
    uploader : int
    friend_id : int
    isInterest : Optional[bool] = None

class CommentArticle(BaseModel):
    article_id : int
    comment : str

class FullArticleResponse(BaseModel):
    article : str
    media   : List[str]

class InterestArticle(BaseModel):
    id : int
    interest : bool
#===========================================================
#=================ADS
class ActionType(str, Enum):
    interest = "interest"
    comment = "comment"

class ArticleNotification(BaseModel):
    article_id : int
    title : str
    user_id : int
    name : str
    surname : str
    uploader : int
    action : ActionType
    time_of_action: datetime  # Timestamp of the action

class UserResponse:
    def __init__(self, user_data: dict, pictures: List[FileResponse]):
        self.user_data = user_data
        self.pictures = pictures
            
class ChatRoom(BaseModel):
    chat_id : Optional[int] = None
    user : int
    user0 : int
    message : str