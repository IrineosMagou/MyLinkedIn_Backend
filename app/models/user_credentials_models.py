from dataclasses import dataclass


@dataclass
class ChangePasswordModel:
    id: int
    new_password: str
    current_password: str

@dataclass
class FetchedPasswordModel:
    hashed_password: str

@dataclass
class ChangeEmailModel:
    id: int
    current_mail: str
    new_mail: str
    password: str

@dataclass
class FetchedEmailModel:
     email: str
