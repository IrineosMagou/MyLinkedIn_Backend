#============ARTICLES
from pydantic import BaseModel
from typing import Optional , List
from fastapi import UploadFile, File, Form

class ArticleResponse(BaseModel):
    id   : int
    name : str
    surname: str
    art_id : int
    title: str
    uploader : int
    category_name : str
    isInterest : Optional[bool] = None

class FriendInterestArticle(BaseModel): #If i use article : ArticleResponse , after teh query it expects data(dictionary) and another input(friend_id)
    id   : int
    name : str
    surname: str
    art_id : int
    title: str
    uploader : int
    friend_id : int
    category_name : str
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

class UploadArticleSchema(BaseModel):
    category_name: str
    article_title: str
    article_text: str
    article_media: List[UploadFile] = File(None)

class UploadArticleSchema(BaseModel):
    article_title: str
    article_text: str
    category_name: Optional[str] = None
    # We don't put the List[UploadFile] here because Pydantic 
    # struggles to "validate" raw binary streams in a standard schema.

    @classmethod
    def as_form(
        cls,
        article_title: str = Form(...),
        article_text: str = Form(...),
        category_name: Optional[str] = Form(None),
    ):
        return cls(
            article_title=article_title,
            article_text=article_text,
            category_name=category_name
        )