from fastapi import APIRouter, Form
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from supabase import create_client
load_dotenv()

router = APIRouter()

class LoginRequest(BaseModel):
    email: str
    password: str

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

@router.post("/auth/login")
def login(request: LoginRequest = Form(...)):
    try:
        data = client.auth.sign_in_with_password({
            "email": request.email,
            "password": request.password
        })
        return {"message": "User logged in successfully", "status_code": 200, "data": data.user.user_metadata, "token": data.session.access_token}
    except Exception as e:
        return {"message": str(e), "status_code": 500}