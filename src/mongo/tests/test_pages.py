"""
Test suite for the Pages module.

This module contains unit tests for all page-related operations including:
- Creating and retrieving pages
- Managing posts in pages
- Updating page information
- Deleting pages
"""

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.pages import (
    create_page, get_page_by_id, get_all_pages, update_page,
    delete_page, add_post, remove_post
)


def reset_test_pages():
    """
    Clean up test data by removing all test pages.

    Uses regex pattern "^test_" to identify and delete test records only.
    """
    db["Pages"].delete_many({"_id": {"$regex": "^test_"}})


def test_pages():
    """
    Test all page operations.

    Tests the following operations:
    1. Create a page with tags
    2. Retrieve a page by ID
    3. Get all pages from the database
    4. Add and remove posts from a page
    5. Update page information
    6. Delete a page and verify deletion
    """
    print("=== TEST PAGES ===")
    reset_test_pages()

    # Create a test page with tags
    create_page("test_p1", "Page 1", ["news", "sport"])

    # Test: Retrieve page by ID and verify name
    page = get_page_by_id("test_p1")
    assert page is not None
    assert page["name"] == "Page 1"

    # Test: Get all pages and verify it returns a list
    pages = get_all_pages()
    assert isinstance(pages, list)

    # Test: Add a post to the page and verify
    add_post("test_p1", "test_post1")
    page = get_page_by_id("test_p1")
    assert "test_post1" in page["posts"]

    # Test: Remove a post from the page and verify removal
    remove_post("test_p1", "test_post1")
    page = get_page_by_id("test_p1")
    assert "test_post1" not in page["posts"]

    # Test: Update page information and verify update
    update_page("test_p1", {"name": "Page 1 modifiée"})
    page = get_page_by_id("test_p1")
    assert page["name"] == "Page 1 modifiée"

    # Test: Delete page and verify deletion
    delete_page("test_p1")
    assert get_page_by_id("test_p1") is None

    print("✅ test_pages OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_pages()