# app/dependencies.py

#This file needs changes. The imports should move ath teh top of the file: Python re-evaluates import paths on every request.
from fastapi import Depends
from fastapi import Depends
from aiosqlite import Connection
from app.db.session import get_db
from app.config import PICTURES_DIR
from app.config import MEDIA_DIR
from app.repositories.user_credentials_repository import UserCredentialsRepository
from app.repositories.connections_repository import UserConnectionsRepository
from app.repositories.user_search_repository import UserSearchRepositorty
from app.repositories.user_info_repository import UserInfoRepository
from app.repositories.user_credentials_repository import UserCredentialsRepository
from app.repositories.articles_repository import ArticleRepository

from app.services.new_user_service import NewUserService
from app.services.sign_in_service import SignInService
from app.services.connections_service import ConnectionsService
from app.services.user_search_service import UserSearchService
from app.services.user_info_service import UserInformationService
from app.services.credential_updates_service import ChangesCredentialsService
from app.services.articles_service import ArticlesService



# ----- For new User
def get_user_repo(db: Connection = Depends(get_db)):
    return UserCredentialsRepository(db)

def get_new_user_service(repo = Depends(get_user_repo)):
    return NewUserService(repo, PICTURES_DIR)

# ----- For Sign In
def get_sign_in_service(repo = Depends(get_user_repo)):
    return SignInService(repo)

# ----- For Connections
def get_connections_repo(db: Connection = Depends(get_db)):
    return UserConnectionsRepository(db)

def get_connections_service(repo = Depends(get_connections_repo)):
    return ConnectionsService(repo)

# ----- For User Search
def get_search_repo(db: Connection = Depends(get_db)):
    return UserSearchRepositorty(db)

def get_search_service(repo = Depends(get_search_repo)):
    return UserSearchService(repo)

# ----- For User Information
def get_information_repo(db: Connection = Depends(get_db)):
    return UserInfoRepository(db)

def get_user_info_service(repo = Depends(get_information_repo)):
    return UserInformationService(repo)

# ----- For Update Credentials
def update_credentials_repo(db: Connection = Depends(get_db)):
    return UserCredentialsRepository(db)

def get_update_credentials_service(repo = Depends(update_credentials_repo)):
    return ChangesCredentialsService(repo)

# ----- For Articles
def get_articles_repo(db: Connection = Depends(get_db)):
    return ArticleRepository(db)

def get_articles_service(repo = Depends(get_articles_repo)):
    return ArticlesService(repo, MEDIA_DIR)