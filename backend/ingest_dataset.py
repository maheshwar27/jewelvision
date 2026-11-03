
from pathlib import Path

from PIL import Image as PILImage
from sqlalchemy import select

from app.database import SessionLocal
from app.ml.embedding import DINOv2Embedder
from app.models import Image
from app.services.image_service import create_image


# Project root/data/images
DATASET_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "images"
)

SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


def find_images(dataset_dir: Path):
    for path in dataset_dir.rglob("*"):
        if (
            path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
        ):
            yield path


def main():

    if not DATASET_DIR.exists():
        raise FileNotFoundError(
            f"Dataset directory not found: {DATASET_DIR}"
        )

    image_paths = list(find_images(DATASET_DIR))

    print(f"Found {len(image_paths)} images.")

    if not image_paths:
        return

    db = SessionLocal()

    embedder = None

    try:
        for index, image_path in enumerate(image_paths, start=1):

            category = image_path.parent.name

            # Store a portable relative path
            relative_path = image_path.relative_to(
                DATASET_DIR
            ).as_posix()

            print(
                f"[{index}/{len(image_paths)}] "
                f"{relative_path}"
            )

            existing_image = db.scalar(
                select(Image).where(
                    Image.filename == image_path.name,
                    Image.category == category,
                )
            )

            # Update paths for existing records.
            # No need to regenerate their embeddings.
            if existing_image:
                if existing_image.storage_path != relative_path:
                    existing_image.storage_path = relative_path
                    db.commit()

                print("    Existing record: path updated.")
                continue

            try:
                if embedder is None:
                    print("Loading DINOv2 model...")
                    embedder = DINOv2Embedder()

                image = PILImage.open(
                    image_path
                ).convert("RGB")

                embedding = embedder.generate_embedding(image)

                create_image(
                    db=db,
                    filename=image_path.name,
                    category=category,
                    storage_path=relative_path,
                    embedding=embedding,
                )

                print("    New image saved successfully.")

            except Exception as e:
                db.rollback()
                print(f"    ERROR: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    main()