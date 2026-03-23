"""
Test suite for the Groups module.

This module contains unit tests for all group-related operations including:
- Creating and retrieving groups
- Managing posts in groups
- Updating group information
- Deleting groups
"""

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.groups import (
    create_group, get_group_by_id, get_all_groups, update_group,
    delete_group, add_post, remove_post
)


def reset_test_groups():
    """
    Clean up test data by removing all test groups.

    Uses regex pattern "^test_" to identify and delete test records only.
    """
    db["Groups"].delete_many({"_id": {"$regex": "^test_"}})


def test_groups():
    """
    Test all group operations.

    Tests the following operations:
    1. Create a group with tags
    2. Retrieve a group by ID
    3. Get all groups from the database
    4. Add and remove posts from a group
    5. Update group information
    6. Delete a group and verify deletion
    """
    print("=== TEST GROUPS ===")
    reset_test_groups()

    # Create a test group with tags
    create_group("test_g1", "Groupe 1", ["tech", "ai"])

    # Test: Retrieve group by ID and verify name
    group = get_group_by_id("test_g1")
    assert group is not None
    assert group["name"] == "Groupe 1"

    # Test: Get all groups and verify it returns a list
    groups = get_all_groups()
    assert isinstance(groups, list)

    # Test: Add a post to the group and verify
    add_post("test_g1", "test_post1")
    group = get_group_by_id("test_g1")
    assert "test_post1" in group["posts"]

    # Test: Remove a post from the group and verify removal
    remove_post("test_g1", "test_post1")
    group = get_group_by_id("test_g1")
    assert "test_post1" not in group["posts"]

    # Test: Update group information and verify update
    update_group("test_g1", {"name": "Groupe 1 modifié"})
    group = get_group_by_id("test_g1")
    assert group["name"] == "Groupe 1 modifié"

    # Test: Delete group and verify deletion
    delete_group("test_g1")
    assert get_group_by_id("test_g1") is None

    print("✅ test_groups OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_groups()