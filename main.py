from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from backend.auth.signup import router as signup_router
from backend.auth.login import router as login_router
from backend.user.user_details import router as user_details_router
from backend.github.get_repos import router as get_repos_router
from backend.github.get_user import router as get_user_router
from backend.github.repo_workspace import router as repo_workspace_router

app = FastAPI()

_cors_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

if _frontend_url := os.getenv("FRONTEND_URL"):
    _cors_origins.append(_frontend_url.rstrip("/"))

if _extra_origins := os.getenv("CORS_ORIGINS"):
    _cors_origins.extend(
        origin.strip().rstrip("/")
        for origin in _extra_origins.split(",")
        if origin.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(signup_router)
app.include_router(login_router)
app.include_router(user_details_router)
app.include_router(get_user_router)
app.include_router(get_repos_router)
app.include_router(repo_workspace_router)
@app.get("/")
def read_root():
    return {"message": "Hello, World!"}