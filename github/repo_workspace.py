from fastapi import APIRouter, Header, Form
from pydantic import BaseModel
from supabase import create_client
from dotenv import load_dotenv
import os
import requests
import base64
from backend.github.github_utils import get_github_access_token

load_dotenv()

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

router = APIRouter()


def _github_headers(github_token: str) -> dict:
    return {
        "Authorization": f"Bearer {github_token}",
        "Accept": "application/vnd.github+json",
    }


def _auth_github_token(authorization: str) -> str:
    token = authorization.split(" ")[1]
    user = client.auth.get_user(token)
    return get_github_access_token(user.user.id)


@router.get("/github/repos/{owner}/{repo}")
def get_repo(owner: str, repo: str, authorization: str = Header(...)):
    try:
        github_token = _auth_github_token(authorization)
        response = requests.get(
            f"https://api.github.com/repos/{owner}/{repo}",
            headers=_github_headers(github_token),
        )
        if response.status_code != 200:
            return {
                "message": response.json().get("message", "Failed to fetch repository"),
                "status_code": response.status_code,
            }
        return {"message": "Repository", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}


@router.get("/github/repos/{owner}/{repo}/pulls")
def list_pulls(owner: str, repo: str, authorization: str = Header(...)):
    try:
        github_token = _auth_github_token(authorization)
        response = requests.get(
            f"https://api.github.com/repos/{owner}/{repo}/pulls",
            headers=_github_headers(github_token),
            params={"state": "all", "per_page": 50, "sort": "updated", "direction": "desc"},
        )
        if response.status_code != 200:
            return {
                "message": response.json().get("message", "Failed to fetch pull requests"),
                "status_code": response.status_code,
            }
        return {"message": "Pull requests", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}


@router.post("/github/repos/{owner}/{repo}/pulls")
def create_pull(
    owner: str,
    repo: str,
    authorization: str = Header(...),
    title: str = Form(...),
    body: str = Form(...),
    head: str = Form(...),
    base: str = Form(...),
):
    try:
        github_token = _auth_github_token(authorization)
        response = requests.post(
            f"https://api.github.com/repos/{owner}/{repo}/pulls",
            headers=_github_headers(github_token),
            json={"title": title, "body": body, "head": head, "base": base},
        )
        if response.status_code not in (200, 201):
            return {
                "message": response.json().get("message", "Failed to create pull request"),
                "status_code": response.status_code,
            }
        return {"message": "Pull request created", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}


@router.get("/github/repos/{owner}/{repo}/contents")
def get_contents(
    owner: str,
    repo: str,
    authorization: str = Header(...),
    path: str = "",
):
    try:
        github_token = _auth_github_token(authorization)
        url = f"https://api.github.com/repos/{owner}/{repo}/contents"
        if path:
            url = f"{url}/{path}"

        response = requests.get(url, headers=_github_headers(github_token))
        if response.status_code != 200:
            return {
                "message": response.json().get("message", "Failed to fetch contents"),
                "status_code": response.status_code,
            }
        return {"message": "Contents", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}


@router.post("/github/repos/{owner}/{repo}/contents")
def update_contents(
    owner: str,
    repo: str,
    authorization: str = Header(...),
    path: str = Form(...),
    content: str = Form(...),
    message: str = Form(...),
    sha: str = Form(...),
    branch: str = Form(...),
):
    try:
        github_token = _auth_github_token(authorization)
        encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
        response = requests.put(
            f"https://api.github.com/repos/{owner}/{repo}/contents/{path}",
            headers=_github_headers(github_token),
            json={
                "message": message,
                "content": encoded,
                "sha": sha,
                "branch": branch,
            },
        )
        if response.status_code not in (200, 201):
            return {
                "message": response.json().get("message", "Failed to update file"),
                "status_code": response.status_code,
            }
        return {"message": "File updated", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}
