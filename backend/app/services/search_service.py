from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Image


def find_similar_images(
    db: Session,
    query_embedding: list[float],
    limit: int = 5,
):
    distance = Image.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(
            Image.id,
            Image.filename,
            Image.category,
            Image.storage_path,
            distance.label("distance"),
        )
        .order_by(distance)
        .limit(limit)
    )

    return db.execute(statement).all()