from fastapi import APIRouter
from .login_registration_routes import router as login_registration_routes
from .articles_routes import router as articles_routes
from .connections_routes import router as connections_routes
from .ads_routes import router as ads_routes
from .user_information_routes import router as user_information_routes
from .admins_routes import router as admin_routes
from .chat_routes import router as chat_routes


router = APIRouter()

router.include_router(login_registration_routes)
router.include_router(articles_routes)
router.include_router(connections_routes)
router.include_router(ads_routes)
router.include_router(user_information_routes)
router.include_router(admin_routes)
router.include_router(chat_routes)