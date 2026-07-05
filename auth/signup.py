from fastapi import APIRouter, Form
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from supabase import create_client
load_dotenv()

router = APIRouter()

class SignupRequest(BaseModel):
    email: str
    password: str

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

@router.post("/auth/signup")
def signup(request: SignupRequest = Form(...)):
    try:
        data = client.auth.sign_up(
        {
            "email": request.email,
            "password": request.password
        }
        )
    except Exception as e:
        return {"message": str(e), "status_code": 500}
    return {"message": "User signed up successfully", "status_code": 200, "data": data.user.user_metadata}
