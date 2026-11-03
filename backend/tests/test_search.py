
from pathlib import Path

from app.api.routes.search import embedder


def test_search_rejects_non_image_file(test_client):
    files = {
        "file": ("document.txt", b"This is a text file.", "text/plain")
    }

    response = test_client.post("/api/search/", files=files)

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Uploaded file must be an image."
    }


def test_search_requires_file(test_client):
    response = test_client.post("/api/search/")

    assert response.status_code == 422


def test_search_returns_similar_images(
    test_client,
    sample_images,
    monkeypatch,
):
    # Use a fixed embedding instead of running DINOv2
    query_embedding = [1.0] + [0.0] * 767

    monkeypatch.setattr(
        embedder,
        "generate_embedding",
        lambda image: query_embedding,
    )

    project_root = Path(__file__).resolve().parents[2]

    image_path = (
        project_root
        / "data"
        / "images"
        / "necklace"
        / "necklace_3.jpg"
    )

    assert image_path.is_file(), "Test image not found."

    with image_path.open("rb") as image:
        files = {
            "file": (
                image_path.name,
                image,
                "image/jpeg",
            )
        }

        response = test_client.post("/api/search/", files=files)

    assert response.status_code == 200

    data = response.json()

    assert data["query_filename"] == "necklace_3.jpg"
    assert len(data["results"]) == 5

    for result in data["results"]:
        assert "id" in result
        assert "filename" in result
        assert "category" in result
        assert "distance" in result

    distances = [
        result["distance"]
        for result in data["results"]
    ]

    assert distances == sorted(distances)
    assert distances[0] < 0.001


def test_search_rejects_corrupted_image(test_client):
    files = {
        "file": (
            "corrupted.jpg",
            b"This is not a real image.",
            "image/jpeg",
        )
    }

    response = test_client.post("/api/search/", files=files)

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Uploaded file is not a valid image."
    }
