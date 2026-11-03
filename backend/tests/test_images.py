from fastapi.testclient import TestClient

from app.main import app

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
