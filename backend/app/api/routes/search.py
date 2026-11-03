from io import BytesIO

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image as PILImage, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.database import get_db
from app.ml.embedding import DINOv2Embedder
from app.services.search_service import find_similar_images


router = APIRouter(
    prefix="/api/search",
    tags=["Search"],
)


# Load DINOv2 once when the API starts
embedder = DINOv2Embedder()


@router.post("/")
async def search_similar_images(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must be an image.",
        )

    try:
        image_bytes = await file.read()

        image = PILImage.open(
            BytesIO(image_bytes)
        ).convert("RGB")

        query_embedding = embedder.generate_embedding(
            image
        )

        results = find_similar_images(
            db=db,
            query_embedding=query_embedding,
            limit=5,
        )

        return {
            "query_filename": file.filename,
            "results": [
                {
                    "id": result.id,
                    "filename": result.filename,
                    "category": result.category,
                    "storage_path": result.storage_path,
                    "distance": float(result.distance),
                }
                for result in results
            ],
        }

    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid image."
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)
    )