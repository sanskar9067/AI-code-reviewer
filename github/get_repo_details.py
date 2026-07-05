from fastapi import APIRouter, Header
from supabase import create_client
from dotenv import load_dotenv
import os
import requests
load_dotenv()

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

router = APIRouter()

@router.get("/github/getrepodetails")
def get_repo_details(authorization: str = Header(...)):
    try:
        token = authorization.split(" ")[1]
        data = client.auth.get_user(token)
        github_access_token = client.table("user_details").select("github_access_token").eq("auth_id", data.user.id).execute()
        github_url = f"https://api.github.com/user/repos"
        headers = {
            "Authorization": f"Bearer {github_access_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        response = requests.get(github_url, headers=headers)
        print(response.json())
        return {"message": "Repo details", "status_code": 200, "data": response.json()}
    except Exception as e:
        return {"message": str(e), "status_code": 500}