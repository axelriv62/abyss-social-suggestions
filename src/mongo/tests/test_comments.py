"""
Test suite for the Comments module.

This module contains unit tests for all comment-related operations including:
- Creating comments
- Retrieving comments by ID or post
- Updating comment content
- Deleting comments
"""

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.comments import (
    create_comment, get_comment_by_id, get_all_comments, get_comments_by_post,
    update_comment, delete_comment
)
from src.mongo.utils.posts import create_post, delete_post
from src.mongo.utils.users import create_user, delete_user


def reset_test_comments():
    """
    Clean up test data by removing all test comments, posts, and users.

    Uses regex pattern "^test_" to identify and delete test records only.
    """
    db["Comments"].delete_many({"_id": {"$regex": "^test_"}})
    db["Posts"].delete_many({"_id": {"$regex": "^test_"}})
    db["Users"].delete_many({"_id": {"$regex": "^test_"}})


def test_comments():
    """
    Test all comment operations.

    Tests the following operations:
    1. Create multiple comments for a post
    2. Retrieve a comment by ID
    3. Get all comments from the database
    4. Get all comments for a specific post
    5. Update a comment's content
    6. Delete comments and verify deletion
    """
    print("=== TEST COMMENTS ===")
    reset_test_comments()

    # Create a test user and post to associate with comments
    create_user("test_u1", "alice", "alice@test.com")
    create_post("test_post1", "test_u1", "Post pour commentaires")

    # Create test comments
    create_comment("test_c1", "test_post1", "Premier commentaire")
    create_comment("test_c2", "test_post1", "Deuxième commentaire")

    # Test: Retrieve a comment by ID and verify its post association
    comment = get_comment_by_id("test_c1")
    assert comment is not None
    assert comment["postId"] == "test_post1"

    # Test: Get all comments and verify it returns a list
    comments = get_all_comments()
    assert isinstance(comments, list)

    # Test: Get all comments for a specific post
    post_comments = get_comments_by_post("test_post1")
    assert len(post_comments) >= 2

    # Test: Update a comment and verify the update
    update_comment("test_c1", {"content": "Commentaire modifié"})
    comment = get_comment_by_id("test_c1")
    assert comment["content"] == "Commentaire modifié"

    # Test: Delete comments and verify deletion
    delete_comment("test_c1")
    delete_comment("test_c2")
    delete_post("test_post1")
    delete_user("test_u1")

    assert get_comment_by_id("test_c1") is None
    assert get_comment_by_id("test_c2") is None

    print("✅ test_comments OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_comments()