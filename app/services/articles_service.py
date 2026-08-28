from fastapi import UploadFile
from app.db.queries.article_queries import *
from app.repositories.articles_repository import ArticleRepository
from app.recommendations.system import get_recommendations_for_user
from app.exceptions.exceptions import DatabaseError, InternalError
from app.models.articles_models import *
from datetime import datetime
from pathlib import Path
import aiofiles
import shutil
import uuid
import os


class ArticlesService():
    def __init__(
        self,
        repo: ArticleRepository,
        media_dir: Path
    ):
        self.repo = repo
        self.media_dir = media_dir
        self.media_dir.mkdir(parents=True, exist_ok=True)

    def get_user_feed_articles(self, user_id: int) -> dict[int, ArticleDTOModel]:

        recommendations = get_recommendations_for_user(user_id)
        try:
            articles = self.repo.get_feed_articles(user_id)
            print(f"-----------This is the service{articles}")

            recommended_articles = self.repo.fetch_articles_by_ids(recommendations)
        except DatabaseError as e:
            raise InternalError("Could not fetch user articles.") from e
        all_articles = list(articles) + list(recommended_articles)
        feed_registry = {}

        for article in all_articles:
            if article.article_id not in feed_registry:
                
                feed_registry[article.article_id] = ArticleDTOModel(
                    article_id=article.article_id,
                    first_name=article.first_name,
                    last_name=article.last_name,
                    article_title=article.article_title,
                    uploader_id=article.uploader_id,
                    user_connection_id=getattr(article, "user_connection_id", None),
                    article_category=article.article_category,
                    group=list(article.group_tag) if isinstance(article.group_tag, list) else [article.group_tag],
                )

            else:
                if article.group_tag not in feed_registry[article.article_id].group:
                    feed_registry[article.article_id].group.append(article.group_tag)

        return feed_registry
    
    def get_full_article(#only sending the full article.frontend has the rest info
            self,
            art_id : int
    )-> FullArticleModel:
        try:
            get_full_article = self.repo.fetch_full_article(art_id)
        except DatabaseError as e:
            raise InternalError("Could not fetch full article.") from e
        
        return get_full_article

    async def upload_articles(
            self ,
            upload: UploadArticleModel
    )-> int:
        category_id = self.repo.fetch_article_category_id(upload.category_name)
    
        data = QueryUploadArticleModel(
            uploader_id=upload.uploader_id,
            article_title=upload.article_title,
            article_text=upload.article_text,
            article_category_id=category_id,
            timestamp=datetime.utcnow().isoformat()
        )
        
        article_id = self.repo.insert_article_data(data)

        if upload.media:
            saved_paths = []
            try:
                # for file in upload.media:
                    # Create DB record first to get unique ID
                    media_id = self.repo.insert_media_record(article_id, upload.media.content_type)
                    
                    # Generate path using the ID
                    ext = Path(upload.media.filename).suffix
                    file_path = self.media_dir / f"{media_id}{ext}"
                    
                    # Save the physical upload.media
                    await self._write_to_disk(upload.media, file_path)
                    saved_paths.append(file_path)
                    
                    # Update DB with the final path
                    self.repo.update_media_path(media_id, str(file_path))

            except Exception as e:
                # Cleanup: If any file fails, delete saved files and DB entry
                for path in saved_paths:
                    if path.exists(): path.unlink()
                # You might want a repo.delete_article(article_id) here too
                raise e

        return article_id

    async def _write_to_disk(self, file: UploadFile, path: Path):
        async with aiofiles.open(path, "wb") as out_file:
            while chunk := await file.read(1024 * 1024):
                await out_file.write(chunk)
        await file.close()

    def _cleanup_failed_uploads(self, file_paths: List[Path]):
        for path in file_paths:
            if path.exists():
                path.unlink()


    def article_interest(
            self ,
            id : int ,
            article_id : int ,
            interest : bool
    ):
        ts = datetime.utcnow()
        with self.db_conn as conn:
            if interest == True:
                conn.execute(POST_ARTICLE_INTEREST , ( article_id , id , ts))
                return{"Message " : "Επιτυχής Δήλωση Ενδιαφέρον"}
            else:
                conn.execute(DELETE_ARTICLE_INTEREST,(article_id , id))
                return{"Message " : "Επιτυχής διαγραφή Ενδιαφέρον"}
    
    def article_comment(
            self ,
            id : int ,
            article_id : int ,
            comment : str
    ):
        ts = datetime.utcnow()
        with self.db_conn as conn:
            conn.execute(COMMENT_ARTICLE , (id , article_id , comment , ts))
            return "Επιτυχής σχόλιο"

    def get_user_articles(
            self,
            user_id: int
    )->list[UserArticlesTitlesModel] | None:
        try:
            user_articles = self.repo.fetch_user_articles(user_id)
        except DatabaseError as e:
            raise InternalError("Could not fetch user articles titles.") from e
        
        return user_articles
       
    
    
