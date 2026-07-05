from supabase import create_client
from dotenv import load_dotenv
import os

load_dotenv()

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))


def get_github_access_token(auth_id: str) -> str:
    result = (
        client.table("user_details")
        .select("github_access_token")
        .eq("auth_id", auth_id)
        .execute()
    )
    if not result.data:
        raise ValueError("User details not found. Please complete your profile.")
    return result.data[0]["github_access_token"]
