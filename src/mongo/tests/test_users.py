"""
Test suite for the Users module.

This module contains unit tests for all user-related operations including:
- Creating and retrieving users
- Managing friend relationships
- Managing group memberships
- Managing page follows
- Updating user information
"""

from datetime import datetime, timezone

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.users import (
    create_user, get_user_by_id, get_all_users, update_user, delete_user,
    add_friend, remove_friend, add_group, remove_group, add_page, remove_page
)


def reset_test_users() -> None:
    """
    Clean up test users created by this module.
    """
    db["Users"].delete_many({"username": {"$regex": "^test_"}})


def test_users() -> None:
    """
    Test all user operations with ObjectId-based identifiers.
    """
    print("=== TEST USERS ===")
    reset_test_users()

    custom_created_at = datetime(2020, 1, 1, 10, 0, tzinfo=timezone.utc)

    # Create test users and keep their ObjectId values.
    user_id_1 = create_user("test_u1", "alice@test.com", created_at=custom_created_at)
    user_id_2 = create_user("test_u2", "bob@test.com")

    # Test: Retrieve user by ID and verify username + timestamps.
    user = get_user_by_id(user_id_1)
    assert user is not None
    assert user["username"] == "test_u1"
    assert user["created_at"] == custom_created_at

    user2 = get_user_by_id(user_id_2)
    assert user2 is not None
    assert "created_at" in user2

    # Test: Get all users and verify it returns a list.
    users = get_all_users()
    assert isinstance(users, list)

    # Test: Add friend and verify the relationship.
    add_friend(user_id_1, user_id_2)
    user = get_user_by_id(user_id_1)
    assert user_id_2 in user["friends"]

    # Test: Remove friend and verify removal.
    remove_friend(user_id_1, user_id_2)
    user = get_user_by_id(user_id_1)
    assert user_id_2 not in user["friends"]

    # Test: Add group membership and verify.
    add_group(user_id_1, "test_g1")
    user = get_user_by_id(user_id_1)
    assert "test_g1" in user["groups"]

    # Test: Remove group membership and verify removal.
    remove_group(user_id_1, "test_g1")
    user = get_user_by_id(user_id_1)
    assert "test_g1" not in user["groups"]

    # Test: Follow a page and verify.
    add_page(user_id_1, "test_p1")
    user = get_user_by_id(user_id_1)
    assert "test_p1" in user["pages"]

    # Test: Unfollow a page and verify removal.
    remove_page(user_id_1, "test_p1")
    user = get_user_by_id(user_id_1)
    assert "test_p1" not in user["pages"]

    # Test: Update user information and verify update.
    update_user(user_id_1, {"username": "test_u1_updated"})
    user = get_user_by_id(user_id_1)
    assert user["username"] == "test_u1_updated"

    # Test: Delete users and verify deletion.
    delete_user(user_id_1)
    delete_user(user_id_2)

    assert get_user_by_id(user_id_1) is None
    assert get_user_by_id(user_id_2) is None

    print("✅ test_users OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_users()
