import email
from fastapi import APIRouter, Header, Form, File, UploadFile
from dotenv import load_dotenv
import os
from supabase import create_client
from backend.utils.cloudinary.cloudinary_upload import upload_image
from pydantic import BaseModel
load_dotenv()

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

router = APIRouter()

class UserDetails(BaseModel):
    auth_id: str
    first_name: str
    last_name: str
    bio: str
    website: str 
    github: str 
    github_access_token: str
    linkedin: str 

@router.post("/user/setuserdetails")
async def create_user_details(
    authorization: str = Header(...), 
    first_name: str = Form(...),
    last_name: str = Form(...),
    bio: str = Form(...),
    website: str = Form(...),
    github: str = Form(...),
    linkedin: str = Form(...),
    profile_picture: UploadFile = File(...),
    github_access_token: str = Form(...)
):
    try:
        token = authorization.split(" ")[1]
        data = client.auth.get_user(token)
        upload_result = await upload_image(profile_picture)
        print(upload_result)
        if upload_result["success"]:
            profile_picture_url = upload_result["data"]
        else:
            return {"success": False,"message": upload_result["message"], "status_code": 500}

    
        save_data = client.table("user_details").insert({
            "auth_id": data.user.id,
            "first_name": first_name,
            "last_name": last_name,
            "bio": bio,
            "profile_picture": profile_picture_url,
            "website": website,
            "github": github,
            "linkedin": linkedin,
            "github_access_token": github_access_token
        }).execute()
        if save_data:
            return {"message": "User details", "status_code": 200, "data": save_data}
        else:
            return {"message": "User details not saved", "status_code": 500}
    except Exception as e:
        return {"message": str(e), "status_code": 500}

@router.get("/user/getuserdetails")
def get_user_details(authorization: str = Header(...)):
    try:
        token = authorization.split(" ")[1]
        data = client.auth.get_user(token)
        details = client.table("user_details").select("*").eq("auth_id", data.user.id).execute()
        return {"message": "User details", "status_code": 200, "data": {
            "first_name": details.data[0]["first_name"],
            "last_name": details.data[0]["last_name"],
            "bio": details.data[0]["bio"],
            "website": details.data[0]["website"],
            "github": details.data[0]["github"],
            "linkedin": details.data[0]["linkedin"],
            "profile_picture": details.data[0]["profile_picture"],
            "email": data.user.email
        }}
    except Exception as e:
        return {"message": str(e), "status_code": 500}
    