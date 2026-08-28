"""
Domain Models for User Services.

These models represent what the service needs, 
not what the API receives/sends.

"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class UserRegistrationModel:
    id: int | None
    name: str
    surname: str
    email: str
    password_hash: str
    phone: str
    is_active: bool

@dataclass
class CredentialsCheckModel:
    email: str
    password: str

@dataclass
class UserAuthDataModel:
    id: int
    email: str
    password_hash: str
    is_admin: bool

@dataclass
class UserInfoModel:
    id: int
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