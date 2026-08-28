from fastapi import UploadFile, File
from PIL import Image
from app.exceptions.exceptions import InvalidPictureData
import io

async def validate_image(file: UploadFile = File(...)) -> bytes:
    content = await file.read()

    try:
        img = Image.open(io.BytesIO(content))
        img.verify()
    except Exception as e:
        raise InvalidPictureData() from e

    return content