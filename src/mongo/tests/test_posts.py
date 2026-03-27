"""
Test suite for the Posts module.

This module contains unit tests for all post-related operations including:
- Creating and retrieving posts
- Retrieving posts by user
- Updating post content
- Deleting posts
"""

from datetime import datetime, timezone

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.posts import (
    create_post, get_post_by_id, get_all_posts, get_posts_by_user,
    update_post, delete_post
)
from src.mongo.utils.users import create_user, delete_user


def reset_test_posts() -> None:
    """
    Clean up test posts and users created by this module.
    """
    db["Posts"].delete_many({"content": {"$regex": r"^\[test\]"}})
    db["Users"].delete_many({"username": {"$regex": "^test_"}})


def test_posts() -> None:
    """
    Test all post operations with ObjectId-based identifiers.
    """
    print("=== TEST POSTS ===")
    reset_test_posts()

    custom_created_at = datetime(2019, 12, 31, 23, 59, tzinfo=timezone.utc)

    # Create a test user.
    user_id = create_user("test_u_posts", "posts@test.com")

    # Create test posts.
    post_id_1 = create_post(user_id, "[test] Premier post", created_at=custom_created_at)
    post_id_2 = create_post(user_id, "[test] Deuxieme post")

    # Test: Retrieve a post by ID and verify fields.
    post = get_post_by_id(post_id_1)
    assert post is not None
    assert post["userId"] == user_id
    assert post["created_at"] == custom_created_at

    post2 = get_post_by_id(post_id_2)
    assert post2 is not None
    assert "created_at" in post2

    # Test: Get all posts and verify it returns a list.
    posts = get_all_posts()
    assert isinstance(posts, list)

    # Test: Get all posts by a specific user.
    user_posts = get_posts_by_user(user_id)
    assert len(user_posts) >= 2

    # Test: Update a post and verify the update.
    update_post(post_id_1, {"content": "[test] Post modifie"})
    post = get_post_by_id(post_id_1)
    assert post["content"] == "[test] Post modifie"

    # Test: Delete posts and verify deletion.
    delete_post(post_id_1)
    delete_post(post_id_2)
    delete_user(user_id)

    assert get_post_by_id(post_id_1) is None
    assert get_post_by_id(post_id_2) is None

    print("✅ test_posts OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_posts()
