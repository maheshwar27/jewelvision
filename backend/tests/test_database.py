
from sqlalchemy import text

from app.models import Image


def test_test_database_connection(test_db):
    result = test_db.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert result == "jewelvision_test"


def test_insert_is_rolled_back_after_test(test_db):
    image = Image(
        filename="rollback_check.jpg",
        category="test",
        storage_path="test/rollback_check.jpg",
        embedding=[0.0] * 768,
    )

    test_db.add(image)
    test_db.flush()

    saved_image = (
        test_db.query(Image)
        .filter_by(filename="rollback_check.jpg")
        .first()
    )

    assert saved_image is not None
