from pathlib import Path

from PIL import Image as PILImage

from app.database import SessionLocal
from app.ml.embedding import DINOv2Embedder
from app.services.image_service import create_image


DATASET_DIR = Path(
    r"C:\Users\Mettupally Maheshwar\Downloads\Jewellery_Data"
)

SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


def find_images(dataset_dir: Path):
    """
    Recursively find all supported image files.
    """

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

    # Load DINOv2 ONCE.
    embedder = DINOv2Embedder()

    db = SessionLocal()

    try:

        for index, image_path in enumerate(image_paths, start=1):

            # Folder name becomes category.
            category = image_path.parent.name

            print(
                f"[{index}/{len(image_paths)}] "
                f"{category}/{image_path.name}"
            )

            try:

                image = PILImage.open(image_path).convert("RGB")

                embedding = embedder.generate_embedding(image)

                create_image(
                    db=db,
                    filename=image_path.name,
                    category=category,
                    storage_path=str(image_path),
                    embedding=embedding,
                )

                print("    Saved successfully.")

            except Exception as e:

                print(
                    f"    ERROR processing "
                    f"{image_path}: {e}"
                )

    finally:
        db.close()


if __name__ == "__main__":
    main()