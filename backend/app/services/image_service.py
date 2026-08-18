from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Image


def create_image(
    db: Session,
    filename: str,
    category: str,
    storage_path: str,
    embedding: list[float],
) -> Image:

    existing_image = db.scalar(
        select(Image).where(
            Image.filename == filename,
            Image.category == category,
        )
    )

    if existing_image:
        return existing_image

    image = Image(
        filename=filename,
        category=category,
        storage_path=storage_path,
        embedding=embedding,
    )

    db.add(image)
    db.commit()
    db.refresh(image)

    return image