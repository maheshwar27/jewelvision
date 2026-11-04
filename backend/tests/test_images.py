from fastapi.testclient import TestClient

from app.main import app
from app.models import Image

client = TestClient(app)


def test_get_existing_image(test_client, sample_images):
    image = sample_images[0]

    response = test_client.get(f"/api/images/{image.id}")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/")


def test_get_nonexistent_image(test_client):
    response = test_client.get("/api/images/999999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Image not found in database."
    }


def test_get_image_with_invalid_id(test_client):
    response = test_client.get("/api/images/invalid")

    assert response.status_code == 422



def test_get_image_when_file_is_missing(test_client, test_db):
    image = Image(
        filename="missing_image.jpg",
        category="test",
        storage_path="necklace/file_that_does_not_exist.jpg",
        embedding=[0.0] * 768,
    )

    test_db.add(image)
    test_db.flush()

    response = test_client.get(f"/api/images/{image.id}")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Image file not found on server."
    }
