"""
Test suite for the Comments module.

This module contains unit tests for all comment-related operations including:
- Creating comments
- Retrieving comments by ID or post
- Updating comment content
- Deleting comments
"""

from datetime import datetime, timezone

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.comments import (
    create_comment, get_comment_by_id, get_all_comments, get_comments_by_post,
    update_comment, delete_comment
)
from src.mongo.utils.posts import create_post, delete_post
from src.mongo.utils.users import create_user, delete_user


def reset_test_comments() -> None:
    """
    Clean up test comments, posts, and users created by this module.
    """
    db["Comments"].delete_many({"content": {"$regex": r"^\[test\]"}})
    db["Posts"].delete_many({"content": {"$regex": r"^\[test\]"}})
    db["Users"].delete_many({"username": {"$regex": "^test_"}})


def test_comments() -> None:
    """
    Test all comment operations with ObjectId-based identifiers.
    """
    print("=== TEST COMMENTS ===")
    reset_test_comments()

    custom_created_at = datetime(2018, 5, 4, 12, 0, tzinfo=timezone.utc)

    # Create a test user and post to associate with comments.
    user_id = create_user("test_u_comments", "comments@test.com")
    post_id = create_post(user_id, "[test] Post pour commentaires")

    # Create test comments.
    comment_id_1 = create_comment(post_id, "[test] Premier commentaire", created_at=custom_created_at)
    comment_id_2 = create_comment(post_id, "[test] Deuxieme commentaire")

    # Test: Retrieve a comment by ID and verify fields.
    comment = get_comment_by_id(comment_id_1)
    assert comment is not None
    assert comment["postId"] == post_id
    assert comment["created_at"] == custom_created_at

    comment2 = get_comment_by_id(comment_id_2)
    assert comment2 is not None
    assert "created_at" in comment2

    # Test: Get all comments and verify it returns a list.
    comments = get_all_comments()
    assert isinstance(comments, list)

    # Test: Get all comments for a specific post.
    post_comments = get_comments_by_post(post_id)
    assert len(post_comments) >= 2

    # Test: Update a comment and verify the update.
    update_comment(comment_id_1, {"content": "[test] Commentaire modifie"})
    comment = get_comment_by_id(comment_id_1)
    assert comment["content"] == "[test] Commentaire modifie"

    # Test: Delete comments and verify deletion.
    delete_comment(comment_id_1)
    delete_comment(comment_id_2)
    delete_post(post_id)
    delete_user(user_id)

    assert get_comment_by_id(comment_id_1) is None
    assert get_comment_by_id(comment_id_2) is None

    print("✅ test_comments OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_comments()
