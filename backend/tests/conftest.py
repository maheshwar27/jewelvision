
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import get_db
from app.main import app
from app.models import Image


@pytest.fixture(scope="session")
def test_engine():
    database_url = os.getenv("TEST_DATABASE_URL")

    if not database_url:
        raise ValueError("TEST_DATABASE_URL is not set")

    engine = create_engine(database_url)

    yield engine

    engine.dispose()


@pytest.fixture
def test_db(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def test_client(test_db):
    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_images(test_db):
    images = []

    for i in range(5):
        embedding = [0.0] * 768
        embedding[0] = 1.0
        embedding[1] = i * 0.1

        image = Image(
            filename=f"test_image_{i}.jpg",
            category="test",
            storage_path="necklace/necklace_3.jpg",
            embedding=embedding,
        )

        test_db.add(image)
        images.append(image)

    test_db.flush()

    return images
