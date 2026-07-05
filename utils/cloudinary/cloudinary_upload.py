import cloudinary
import os
from cloudinary.uploader import upload
from fastapi import UploadFile
from dotenv import load_dotenv
load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

async def upload_image(image: UploadFile):
    try:
        upload_result = upload(image.file, public_id=image.filename)
        print(upload_result["secure_url"])
        return {"success": True,"message": "Image uploaded successfully", "status_code": 200, "data": upload_result["secure_url"]}
    except Exception as e:
        return {"success": False,"message": str(e), "status_code": 500}