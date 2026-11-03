
from pathlib import Path
from mimetypes import guess_type

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Image


router = APIRouter(
    prefix="/api/images",
    tags=["Images"],
)


# Project root/data/images
IMAGE_DIRECTORY = (
    Path(__file__).resolve().parents[4]
    / "data"
    / "images"
).resolve()


@router.get("/{image_id}")
def get_image(
    image_id: int,
    db: Session = Depends(get_db),
):
    # Find the image record in PostgreSQL
    image = db.get(Image, image_id)

    if image is None:
        raise HTTPException(
            status_code=404,
            detail="Image not found in database.",
        )

    # Build the absolute path using the stored relative path
    image_path = (
        IMAGE_DIRECTORY / image.storage_path
    ).resolve()

    # Prevent access to files outside data/images
    try:
        image_path.relative_to(IMAGE_DIRECTORY)
    except ValueError:
        raise HTTPException(
            status_code=403,
            detail="Access to this file is not allowed.",
        )

    # Check whether the actual file exists
    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Image file not found on server.",
        )

    media_type, _ = guess_type(image_path.name)

    return FileResponse(
        path=str(image_path),
        media_type=media_type or "application/octet-stream",
    )
