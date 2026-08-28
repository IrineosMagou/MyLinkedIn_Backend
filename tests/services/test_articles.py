from app.services.articles_service import ArticlesService
from app.models.articles_models import *
from app.exceptions.exceptions import *
from unittest.mock import Mock
import pytest

articles: list[FeedArticleModel] = [
    FeedArticleModel(
        article_id=1,
        first_name="Miranda",
        last_name="Sparks",
        article_title="Goal big laugh voice war.",
        uploader_id=2,
        user_connection_id=None,
        article_category="Science",
        group_tag=[
            "user_interest",
            "connection_interest",
        ],
    ),
    FeedArticleModel(
        article_id=2,
        first_name="Michele",
        last_name="Charles",
        article_title="Should explain drug eat white free.",
        uploader_id=8,
        user_connection_id=None,
        article_category="Art",
        group_tag=[
            "user_interest",
            "connection_interest",
        ],
    ),
    FeedArticleModel(
        article_id=5,
        first_name="Timothy",
        last_name="Oliver",
        article_title="North woman measure get quality idea.",
        uploader_id=6,
        user_connection_id=None,
        article_category="Art",
        group_tag=[
            "user_interest",
            "connection_interest",
        ],
    ),
    FeedArticleModel(
        article_id=6,
        first_name="ozzy",
        last_name="string",
        article_title="Their whole whatever individual.",
        uploader_id=1,
        user_connection_id=None,
        article_category="Technology",
        group_tag=[
            "user_upload",
            "connection_upload",
            "user_interest",
            "connection_interest",
        ],
    ),
    FeedArticleModel(
        article_id=7,
        first_name="Julie",
        last_name="Jenkins",
        article_title="Wife be throughout expert PM environmental cost.",
        uploader_id=5,
        user_connection_id=None,
        article_category="Business",
        group_tag=[
            "user_interest",
            "connection_interest",
        ],
    )
]

recommendations = [ FeedArticleModel(
        article_id=8,
        first_name="Nicole",
        last_name="Young",
        article_title="Impact style inside might.",
        uploader_id=9,
        user_connection_id=None,
        article_category="Technology",
        group_tag=[
            "recommendation"
        ],
    ),
]

results: dict[int, ArticleDTOModel] = {
    1: ArticleDTOModel(
        article_id=1,
        first_name="Miranda",
        last_name="Sparks",
        article_title="Goal big laugh voice war.",
        uploader_id=2,
        user_connection_id=None,
        article_category="Science",
        group=[
            "user_interest",
            "connection_interest",
        ],
    ),
    2: ArticleDTOModel(
        article_id=2,
        first_name="Michele",
        last_name="Charles",
        article_title="Should explain drug eat white free.",
        uploader_id=8,
        user_connection_id=None,
        article_category="Art",
        group=[
            "user_interest",
            "connection_interest",
        ],
    ),
    5: ArticleDTOModel(
        article_id=5,
        first_name="Timothy",
        last_name="Oliver",
        article_title="North woman measure get quality idea.",
        uploader_id=6,
        user_connection_id=None,
        article_category="Art",
        group=[
            "user_interest",
            "connection_interest",
        ],
    ),
    6: ArticleDTOModel(
        article_id=6,
        first_name="ozzy",
        last_name="string",
        article_title="Their whole whatever individual.",
        uploader_id=1,
        user_connection_id=None,
        article_category="Technology",
        group=[
            "user_upload",
            "connection_upload",
            "user_interest",
            "connection_interest",
        ],
    ),
    7: ArticleDTOModel(
        article_id=7,
        first_name="Julie",
        last_name="Jenkins",
        article_title="Wife be throughout expert PM environmental cost.",
        uploader_id=5,
        user_connection_id=None,
        article_category="Business",
        group=[
            "user_interest",
            "connection_interest",
        ],
    ),
    8: ArticleDTOModel(
        article_id=8,
        first_name="Nicole",
        last_name="Young",
        article_title="Impact style inside might.",
        uploader_id=9,
        user_connection_id=None,
        article_category="Technology",
        group=[
            "recommendation"
        ],
    ),
}

recommendations_results: dict[int, ArticleDTOModel] = {
    8: ArticleDTOModel(
        article_id=8,
        first_name="Nicole",
        last_name="Young",
        article_title="Impact style inside might.",
        uploader_id=9,
        user_connection_id=None,
        article_category="Technology",
        group=[
            "recommendation"
        ],
    )
}

class TestFeedArticles():
    @pytest.fixture
    def mock_repo(self):
        return Mock()
    
    @pytest.fixture
    def service(self, mock_repo):
        # We pass tmp_path as the pictures_dir so tests are isolated
        return ArticlesService(repo=mock_repo)

    def test_succesfull_feed_articles(self, mock_repo, service, monkeypatch):
        monkeypatch.setattr(
            "app.services.articles_service.get_recommendations_for_user",
            lambda user_id: [8]
        )

        mock_repo.get_feed_articles.return_value = articles
        mock_repo.fetch_articles_by_ids.return_value = recommendations
        feed_results = service.get_user_feed_articles(15)

        assert feed_results == results

    def test_database_error_handling(self, mock_repo, service, monkeypatch):
        mock_repo.get_feed_articles.side_effect = DatabaseError("Whatever Error")
        monkeypatch.setattr(
            "app.services.articles_service.get_recommendations_for_user",
            lambda user_id: [8]
        )
        with pytest.raises(InternalError):
            service.get_user_feed_articles(15)
        mock_repo.get_feed_articles.assert_called_once()

    def test_only_recommendations_articles(self, mock_repo, service, monkeypatch):
        monkeypatch.setattr(
            "app.services.articles_service.get_recommendations_for_user",
            lambda user_id: [8]
        )

        mock_repo.get_feed_articles.return_value = []
        mock_repo.fetch_articles_by_ids.return_value = recommendations
        feed_results = service.get_user_feed_articles(15)

        assert feed_results == recommendations_results

    class TestFullArticle():

        @pytest.fixture
        def mock_repo(self):
            return Mock()

        @pytest.fixture
        def service(self, mock_repo):
            # We pass tmp_path as the pictures_dir so tests are isolated
            return ArticlesService(repo=mock_repo)

        def succesfull_no_media(mock_repo, service):
            mock_repo.fetch_full_article.return_value = FullArticleModel(
                article_text="Hello There, Just testing.",
                article_media=None
            )

            full_view = service.get_full_article(15)

            assert full_view == FullArticleModel(
                                article_text="Hello There, Just testing.",
                                article_media=None
                            )
        
        def test_database_error_handling(self, mock_repo, service):
            mock_repo.fetch_full_article.side_effect = DatabaseError("Whatever Error")
           
            with pytest.raises(InternalError):
                service.get_full_article(15)

            mock_repo.fetch_full_article.assert_called_once()