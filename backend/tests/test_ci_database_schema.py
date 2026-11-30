
from sqlalchemy import inspect


def test_images_table_has_expected_columns(test_engine):
    inspector = inspect(test_engine)

    actual_columns = {
        column["name"]
        for column in inspector.get_columns("images")
    }

    expected_columns = {
        "id",
        "filename",
        "category",
        "storage_path",
        "embedding",
        "created_at",
        "updated_at",
    }

    assert actual_columns == expected_columns, (
        f"Database schema mismatch!\n"
        f"Missing columns: {expected_columns - actual_columns}\n"
        f"Unexpected columns: {actual_columns - expected_columns}"
    )
