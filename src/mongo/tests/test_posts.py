"""
Test suite for the Posts module.

This module contains unit tests for all post-related operations including:
- Creating and retrieving posts
- Retrieving posts by user
- Updating post content
- Deleting posts
"""

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.posts import (
    create_post, get_post_by_id, get_all_posts, get_posts_by_user,
    update_post, delete_post
)
from src.mongo.utils.users import create_user, delete_user


def reset_test_posts():
    """
    Clean up test data by removing all test posts and users.

    Uses regex pattern "^test_" to identify and delete test records only.
    """
    db["Posts"].delete_many({"_id": {"$regex": "^test_"}})
    db["Users"].delete_many({"_id": {"$regex": "^test_"}})


def test_posts():
    """
    Test all post operations.

    Tests the following operations:
    1. Create multiple posts for a user
    2. Retrieve a post by ID
    3. Get all posts from the database
    4. Get all posts by a specific user
    5. Update a post's content
    6. Delete posts and verify deletion
    """
    print("=== TEST POSTS ===")
    reset_test_posts()

    # Create a test user
    create_user("test_u1", "alice", "alice@test.com")

    # Create test posts
    create_post("test_post1", "test_u1", "Premier post")
    create_post("test_post2", "test_u1", "Deuxième post")

    # Test: Retrieve a post by ID and verify its author
    post = get_post_by_id("test_post1")
    assert post is not None
    assert post["userId"] == "test_u1"

    # Test: Get all posts and verify it returns a list
    posts = get_all_posts()
    assert isinstance(posts, list)

    # Test: Get all posts by a specific user
    user_posts = get_posts_by_user("test_u1")
    assert len(user_posts) >= 2

    # Test: Update a post and verify the update
    update_post("test_post1", {"content": "Post modifié"})
    post = get_post_by_id("test_post1")
    assert post["content"] == "Post modifié"

    # Test: Delete posts and verify deletion
    delete_post("test_post1")
    delete_post("test_post2")
    delete_user("test_u1")

    assert get_post_by_id("test_post1") is None
    assert get_post_by_id("test_post2") is None

    print("✅ test_posts OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_posts()