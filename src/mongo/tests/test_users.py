"""
Test suite for the Users module.

This module contains unit tests for all user-related operations including:
- Creating and retrieving users
- Managing friend relationships
- Managing group memberships
- Managing page follows
- Updating user information
"""

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.users import (
    create_user, get_user_by_id, get_all_users, update_user, delete_user,
    add_friend, remove_friend, add_group, remove_group, add_page, remove_page
)


def reset_test_users():
    """
    Clean up test data by removing all test users.

    Uses regex pattern "^test_" to identify and delete test records only.
    """
    db["Users"].delete_many({"_id": {"$regex": "^test_"}})


def test_users():
    """
    Test all user operations.

    Tests the following operations:
    1. Create multiple users
    2. Retrieve a user by ID
    3. Get all users from the database
    4. Add and remove friends
    5. Add and remove group memberships
    6. Add and remove page follows
    7. Update user information
    8. Delete users and verify deletion
    """
    print("=== TEST USERS ===")
    reset_test_users()

    # Create test users
    create_user("test_u1", "alice", "alice@test.com")
    create_user("test_u2", "bob", "bob@test.com")

    # Test: Retrieve user by ID and verify username
    user = get_user_by_id("test_u1")
    assert user is not None
    assert user["username"] == "alice"

    # Test: Get all users and verify it returns a list
    users = get_all_users()
    assert isinstance(users, list)

    # Test: Add friend and verify the relationship
    add_friend("test_u1", "test_u2")
    user = get_user_by_id("test_u1")
    assert "test_u2" in user["friends"]

    # Test: Remove friend and verify removal
    remove_friend("test_u1", "test_u2")
    user = get_user_by_id("test_u1")
    assert "test_u2" not in user["friends"]

    # Test: Add group membership and verify
    add_group("test_u1", "test_g1")
    user = get_user_by_id("test_u1")
    assert "test_g1" in user["groups"]

    # Test: Remove group membership and verify removal
    remove_group("test_u1", "test_g1")
    user = get_user_by_id("test_u1")
    assert "test_g1" not in user["groups"]

    # Test: Follow a page and verify
    add_page("test_u1", "test_p1")
    user = get_user_by_id("test_u1")
    assert "test_p1" in user["pages"]

    # Test: Unfollow a page and verify removal
    remove_page("test_u1", "test_p1")
    user = get_user_by_id("test_u1")
    assert "test_p1" not in user["pages"]

    # Test: Update user information and verify update
    update_user("test_u1", {"username": "alice_updated"})
    user = get_user_by_id("test_u1")
    assert user["username"] == "alice_updated"

    # Test: Delete users and verify deletion
    delete_user("test_u1")
    delete_user("test_u2")

    assert get_user_by_id("test_u1") is None
    assert get_user_by_id("test_u2") is None

    print("✅ test_users OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_users()