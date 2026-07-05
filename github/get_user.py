from fastapi import APIRouter, Header
from supabase import create_client
from dotenv import load_dotenv
import os
import requests
from backend.github.github_utils import get_github_access_token

load_dotenv()

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

router = APIRouter()


@router.get("/github/getuser")
def get_user(authorization: str = Header(...)):
    try:
        token = authorization.split(" ")[1]
        data = client.auth.get_user(token)
        github_access_token = get_github_access_token(data.user.id)

        headers = {
            "Authorization": f"Bearer {github_access_token}",
            "Accept": "application/vnd.github+json",
        }
        response = requests.get("https://api.github.com/user", headers=headers)

        if response.status_code != 200:
            return {
                "message": response.json().get("message", "Failed to fetch GitHub user"),
                "status_code": response.status_code,
            }

        return {"message": "User", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}
