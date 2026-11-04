
from app.services.image_service import create_image


def test_create_new_image(test_db):
    image = create_image(
        db=test_db,
        filename="new_test_image.jpg",
        category="necklace",
        storage_path="necklace/new_test_image.jpg",
        embedding=[0.1] * 768,
    )

    assert image.id is not None
    assert image.filename == "new_test_image.jpg"
    assert image.category == "necklace"
    assert image.storage_path == "necklace/new_test_image.jpg"


def test_create_duplicate_image_returns_existing(test_db, sample_images):
    existing_image = sample_images[0]

    result = create_image(
        db=test_db,
        filename=existing_image.filename,
        category=existing_image.category,
        storage_path="necklace/duplicate.jpg",
        embedding=[0.5] * 768,
    )

    assert result.id == existing_image.id
    assert result.storage_path == existing_image.storage_path
