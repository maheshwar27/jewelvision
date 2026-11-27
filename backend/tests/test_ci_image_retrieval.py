
from PIL import Image as PILImage

from app.models import Image
import app.api.routes.images as images_route


def test_image_is_returned_successfully(
    test_client,
    test_db,
    tmp_path,
    monkeypatch,
):
    # Use a temporary directory instead of the actual dataset.
    monkeypatch.setattr(images_route, "IMAGE_DIRECTORY", tmp_path)

    image_folder = tmp_path / "necklace"
    image_folder.mkdir()

    image_path = image_folder / "test-image.jpg"

    # Create a small sample JPEG image.
    PILImage.new("RGB", (10, 10), color=(255, 0, 0)).save(
        image_path,
        format="JPEG",
    )

    # Insert its database record.
    image_record = Image(
        filename="test-image.jpg",
        category="necklace",
        storage_path="necklace/test-image.jpg",
        embedding=[0.0] * 768,
    )

    test_db.add(image_record)
    test_db.flush()

    # Call the actual image retrieval API.
    response = test_client.get(
        f"/api/images/{image_record.id}"
    )

    # Verify the returned image.
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/jpeg")
    assert response.content == image_path.read_bytes()
