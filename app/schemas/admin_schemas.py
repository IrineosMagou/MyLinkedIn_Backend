from pydantic import BaseModel, EmailStr 

class UserList(BaseModel):
    id : int
    name : str
    surname : str
    email : EmailStr