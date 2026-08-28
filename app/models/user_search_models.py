from dataclasses import dataclass
from typing import Optional

@dataclass
class FetchUserSearchModel:
    id: int
    first_name: str
    last_name: str
    profession: str
    avatar: str

@dataclass
class NotConnectedUserFullViewModel:
    id : int 
    first_name : str
    last_name : str
    email : str
    phone : str
    avatar: str
    profession: str
    employment_agency: str
    age: int
    experience: str
    education: str
    skills: str
    is_age_p : bool
    is_experience_p : bool
    is_education_p : bool
    is_skills_p : bool
    is_employment_p: bool

@dataclass
class UserFullViewModel:
    id : int 
    first_name : str
    last_name : str
    email : str
    phone : Optional[str]
    avatar: Optional[str]
    profession: str
    employment_agency: Optional[str]
    age: Optional[int]
    experience: Optional[str]
    education: Optional[str]
    skills: Optional[str]

@dataclass
class ConnectionStatusUsers:
    user_id: int
    search_user_id: int