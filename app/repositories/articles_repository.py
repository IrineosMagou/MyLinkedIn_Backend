from app.db.queries.article_queries import *
from app.exceptions.exceptions import DatabaseError
# from app.models.articles_models import 
from dataclasses import asdict
from typing import Any, Tuple
from app.models.articles_models import *
import aiosqlite
import logging


logger = logging.getLogger(__name__)


class ArticleRepository():
    def __init__(self, db_conn):
        self.db_conn = db_conn

    def get_feed_articles(self, user_id: int)-> list[FeedArticleModel]:

        params = (
            user_id,
            user_id, user_id, user_id, user_id,
            user_id,
            user_id, user_id, user_id
        )

        rows = self.db_conn.execute(GET_FEED_ARTICLES,params).fetchall()
        print(f"-----------This is the row{rows}")
        return [self._create_feed_model(r) for r in rows]
    
    @classmethod
    def _create_feed_model(cls, row):

        return FeedArticleModel(
            first_name=row[0],
            last_name=row[1],
            article_id=row[2],
            article_title=row[3],
            uploader_id=row[4],
            user_connection_id=row[5],
            article_category=row[6],
            group_tag=row[7],
        )
    


    def fetch_articles_by_ids(self, ids: list[int]):
        if not ids:
            return []
        placeholders = ",".join("?" for _ in ids)

        query = GET_ARTICLES_TITLES_BY_IDS_BASE.format(
            placeholders=placeholders
        )
        try:
            articles = self.db_conn.execute(query, ids).fetchall()
        except aiosqlite.Error:
            logger.exception("Failed to fetch articles by id.")
            raise DatabaseError("Could not fetch articles by id.")
        print(f"\n---------------{articles}")
        return [self._create_model_from_tuple(row) for row in articles]
    

    @classmethod
    def _create_model_from_tuple (cls , row : Tuple[Any])-> ConnectionsUploadedTitlesModel:
        return ConnectionsUploadedTitlesModel(
            first_name=     row[0],
            last_name=      row[1],
            article_id=     row[2], 
            article_title=  row[3],
            uploader_id=    row[4],
            article_category= row[5],
            group_tag=      row[6]
        )
    

    def fetch_full_article(self, article_id: int)-> FullArticleModel:
        try:
            article = self.db_conn.execute(GET_FULL_ARTICLE, (article_id,)).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to fetch full article.")
            raise DatabaseError("Could not fetch full article.")
        return FullArticleModel(
            article_text= article[0],
            article_media= article[1]
        )
    

    def fetch_user_articles(self, user_id:int)-> list[UserArticlesTitlesModel]:
        try:
            articles = self.db_conn.execute(GET_USER_ARTICLES_TITLES, (user_id,)).fetchall()
        except aiosqlite.Error:
            logger.exception("Failed to fetch user article titles.")
            raise DatabaseError("Could not fetch user article titles.")
        return [self._create_model_for_user_titles(row) for row in articles]
    
    @classmethod
    def _create_model_for_user_titles(cls, row: Tuple[Any])-> UserArticlesTitlesModel:
        return UserArticlesTitlesModel(
            article_id= row[0],
            article_title= row[1],
            time_uploaded= row[2],
            article_category= row[3]
        )
        

    def fetch_article_category_id(self, category: str)-> int:
        try:
            category_id = self.db_conn.execute(GET_CATEGORY_ID, (category,)).fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to fetch category id.")
            raise DatabaseError("Could not fetch category id.")
        
        return category_id[0]

    def insert_article_data(self, data: QueryUploadArticleModel)-> int:
        params = tuple(asdict(data).values())
        try:
            cursor = self.db_conn.execute(UPLOAD_ARTICLE,params)

            article_id = cursor.fetchone()
        except aiosqlite.Error:
            logger.exception("Failed to insert artilce in db.")
            raise DatabaseError("Could not insert artilce in db.")
        
        return article_id[0] 
    
    def insert_media_record(self, article_id: int, media_type: str) -> int:
        """Initial insertion to get a unique ID for the filename."""
        try:
            cursor = self.db_conn.execute(INSERT_MEDIA, (article_id, media_type, "PENDING"))
            media_id = cursor.fetchone()[0]
            self.db_conn.commit()
            return media_id
        except aiosqlite.Error:
            logger.exception("Failed to insert media record.")
            raise DatabaseError("Database failure during media metadata creation.")
        
    def update_media_path(self, media_id: int, path: str):
        try:
            self.db_conn.execute(UPDATE_MEDIA_PATH, (path, media_id))
            self.db_conn.commit()
            
        except aiosqlite.Error:
            logger.exception("Failed to insert media record.")
            raise DatabaseError("Database failure during media metadata creation.")
    # @classmethod
    # def _create_model_from_tuple_user (cls , row : Tuple[Any])-> UserUploadedTitlesModel:
    #     return UserUploadedTitlesModel(
    #         first_name=     row[0],
    #         last_name=      row[1],
    #         article_id=     row[2], 
    #         article_title=  row[3],
    #         article_category= row[4]
    #     )
    
    # @classmethod
    # def _create_model_from_tuple_connections (cls , row : Tuple[Any])-> ConnectionsInterestArticlesModel:
    #     return ConnectionsInterestArticlesModel(
    #         first_name=     row[0],
    #         last_name=      row[1],
    #         article_id=     row[2], 
    #         article_title=  row[3],
    #         uploader_id=    row[4],
    #         connection_id=  row[5],
    #         article_category=  row[6]
    #     )

     # def get_user_articles_titles(self, user_id: int)-> UserUploadedTitlesModel:
    #     try:
    #         article_titles = self.db_conn.execute(
    #             GET_USER_UPLOADED_TITLES,
    #             (user_id,)
    #         ).fetchall()
    #     except sqlite3.Error:
    #         logger.exception("Failed to fetch article titles.")
    #         raise DatabaseError("Could not fetch article titles.")
    #     return [self._create_model_from_tuple_user(row) for row in article_titles]
        

    # def get_connections_articles_titles(self, user_id: int)-> ConnectionsUploadedTitlesModel:
    #     try:
    #         article_titles = self.db_conn.execute(
    #             GET_CONNECTIONS_UPLOADED_ARTICLES,
    #             (user_id, user_id)
    #         ).fetchall()
    #     except sqlite3.Error:
    #         logger.exception("Failed to fetch article titles.")
    #         raise DatabaseError("Could not fetch article titles.")
    #     return [self._create_model_from_tuple(row) for row in article_titles]
        

    # def get_connections_interest_articles(self, user_id: int):
    #     try:    
    #         interest_articles = self.db_conn.execute(
    #             GET_CONNECTIONS_INTEREST_ARTICLES_TITLES,
    #             (user_id, user_id, user_id, user_id)
    #         ).fetchall()
    #     except sqlite3.Error:
    #         logger.exception("Failed to fetch connections interest articles.")
    #         raise DatabaseError("Could not fetch connections interest articles.")
    #     return [self._create_model_from_tuple_connections(row) for row in interest_articles]


    # def get_user_interests_ids(self, user_id: int):
    #     try:
    #         user_interest = self.db_conn.execute(
    #             GET_USER_INTEREST,
    #             (user_id,)
    #         ).fetchall()
    #     except sqlite3.Error:
    #         logger.exception("Failed to fetch user's interest articles.")
    #         raise DatabaseError("Could not fetch user's interest articles.")
    #     return [self._create_model_from_tuple(row) for row in user_interest]
