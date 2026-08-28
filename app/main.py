# app/main.py
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import PICTURES_DIR, MEDIA_DIR
from app.api.router import router as api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure directories exist on startup
    os.makedirs(PICTURES_DIR, exist_ok=True)
    os.makedirs(MEDIA_DIR, exist_ok=True)
    print("Startup complete: Directories verified.")
    yield
    print("Application shutting down")

app = FastAPI(lifespan=lifespan)

# Mounts
app.mount("/pictures", StaticFiles(directory=str(PICTURES_DIR)), name="pictures")
app.mount("/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")

# Middleware & Router
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)



