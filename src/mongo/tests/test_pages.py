"""
Test suite for the Pages module.

This module contains unit tests for all page-related operations including:
- Creating and retrieving pages
- Managing posts in pages
- Updating page information
- Deleting pages
"""

from datetime import datetime, timezone

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.pages import (
    create_page, get_page_by_id, get_all_pages, update_page,
    delete_page, add_post, remove_post
)


def reset_test_pages() -> None:
    """
    Clean up test pages created by this module.
    """
    db["Pages"].delete_many({"name": {"$regex": "^test_"}})


def test_pages() -> None:
    """
    Test all page operations with ObjectId-based identifiers.
    """
    print("=== TEST PAGES ===")
    reset_test_pages()

    custom_created_at = datetime(2022, 2, 20, 14, 45, tzinfo=timezone.utc)

    # Create a test page with tags.
    page_id = create_page("test_page_1", ["news", "sport"], created_at=custom_created_at)

    # Test: Retrieve page by ID and verify fields.
    page = get_page_by_id(page_id)
    assert page is not None
    assert page["name"] == "test_page_1"
    assert page["created_at"] == custom_created_at

    # Test: Get all pages and verify it returns a list.
    pages = get_all_pages()
    assert isinstance(pages, list)

    # Test: Add a post to the page and verify.
    add_post(page_id, "test_post_ref")
    page = get_page_by_id(page_id)
    assert "test_post_ref" in page["posts"]

    # Test: Remove a post from the page and verify removal.
    remove_post(page_id, "test_post_ref")
    page = get_page_by_id(page_id)
    assert "test_post_ref" not in page["posts"]

    # Test: Update page information and verify update.
    update_page(page_id, {"name": "test_page_1_updated"})
    page = get_page_by_id(page_id)
    assert page["name"] == "test_page_1_updated"

    # Test: Delete page and verify deletion.
    delete_page(page_id)
    assert get_page_by_id(page_id) is None

    print("✅ test_pages OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_pages()
