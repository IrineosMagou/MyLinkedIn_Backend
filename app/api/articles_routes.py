
from fastapi import  APIRouter,  Depends, UploadFile, File
from app.validation.token_val import *
from app.services.articles_service import *
from app.schemas.article_schemas import *
from app.dependencies import get_articles_service


router = APIRouter(prefix="/articles", tags=["Articles"])
CurrentUser = Annotated[str, Depends(get_current_user)]

# USER_ARTICLES_VIEW
@router.get("/grid", status_code = status.HTTP_200_OK)
async def view_articles(
    current_user: CurrentUser,
    article_service : ArticlesService = Depends(get_articles_service) 
):
    try:
        articles = article_service.get_user_feed_articles(current_user['user'])
    except InternalError:
        raise HTTPException(status_code=500, detail="Error searchinbg for articles.")
    
    return{
        "message": "Articles for User Feed.",
        "articles": articles
    }


# USER_ARTICLES_UPLOAD    
@router.post("/upload_article", status_code = status.HTTP_201_CREATED)
async def upload_article(
    current_user: CurrentUser,
    article_title: str = Form(...),
    article_text: str = Form(...),
    category_name: Optional[str] = Form(None),#remove it from optional
    article_media: UploadFile = File(None), 
    article_service: ArticlesService = Depends(get_articles_service)
):
    article_model = UploadArticleModel(
        article_title=article_title,
        article_text=article_text,
        category_name=category_name,
        media=article_media,
        uploader_id=current_user['user']
    )
    article_id = await article_service.upload_articles(article_model)

    return{
        "message": "Article Succesfully Uploaded.",
        "article_id": article_id    
    }
    


# ARTICLE_FULL_VIEW   
@router.get("/view_article/{article_id}", status_code = status.HTTP_200_OK)
async def get_full_article(
    _:  CurrentUser, 
    article_id: int,
    article_service : ArticlesService = Depends(get_articles_service) 
):
    try:
        get_full_article = article_service.get_full_article(article_id)
    except InternalError:
        raise HTTPException(status_code=500, detail="Error searchinbg for articles.")
    
    return{
        "message": "Full Article.",
        "article": get_full_article
    }
    

#ARTICLE_INTEREST  
@router.post("/interest", status_code = 201)
async def article_interest(current_user: CurrentUser, article: InterestArticle, conn = Depends(establish_conn)):
    interest = ArticlesService(conn)
    int = interest.article_interest(current_user['user'], article.id, article.interest)
    return {"data": int}

#ARTICLE_COMMENT  
@router.post("/comment_article", status_code = 201)
async def article_com(current_user: CurrentUser, comment: CommentArticle, conn = Depends(establish_conn)):
    com = ArticlesService(conn)
    msg = com.article_comment(current_user['user'], comment.article_id, comment.comment)
    return{"Message": msg}



@router.get("/user_articles")
async def my_articles(
    current_user: CurrentUser,
    articles_service: ArticlesService = Depends(get_articles_service)
):
    try:
        titles = articles_service.get_user_articles(current_user['user'])
    except InternalError:
        raise HTTPException(status=500, detail="Could not fetch user articles.")
    
    return {
        "message": "User Uploaded Articles.",
        "articles": titles
        }