from dataclasses import dataclass
from typing import Optional, List
from fastapi import UploadFile

@dataclass
class ArticleDTOModel:
    article_id: int
    first_name: str
    last_name: str
    article_title: str
    uploader_id: Optional[int]
    user_connection_id: Optional[int]
    article_category: str
    group: str

@dataclass
class FeedArticleModel:
    first_name: str
    last_name: str
    article_id: int
    article_title: str
    uploader_id: Optional[int]
    user_connection_id: Optional[int]
    article_category: str
    group_tag: str

@dataclass
class ConnectionsUploadedTitlesModel:
    first_name: str
    last_name: str
    article_id: int
    article_title: str
    uploader_id: int
    article_category: str
    group_tag: str
    
@dataclass
class FullArticleModel:
    article_text: str
    article_media: Optional[str]

@dataclass
class UserArticlesTitlesModel:
    article_id: int
    article_title: str
    time_uploaded: str
    article_category: str

@dataclass
class UploadArticleModel:
    uploader_id : int 
    article_title : str  
    article_text : str 
    category_name : Optional[int] | None
    media: Optional[List[UploadFile]] | None

@dataclass
class QueryUploadArticleModel:
    uploader_id: int
    article_title: str
    article_text: str
    article_category_id: int
    timestamp: str 