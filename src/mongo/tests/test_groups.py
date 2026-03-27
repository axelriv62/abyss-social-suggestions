"""
Test suite for the Groups module.

This module contains unit tests for all group-related operations including:
- Creating and retrieving groups
- Managing posts in groups
- Updating group information
- Deleting groups
"""

from datetime import datetime, timezone

from src.mongo.init import setup_mongodb_schema, db
from src.mongo.utils.groups import (
    create_group, get_group_by_id, get_all_groups, update_group,
    delete_group, add_post, remove_post
)


def reset_test_groups() -> None:
    """
    Clean up test groups created by this module.
    """
    db["Groups"].delete_many({"name": {"$regex": "^test_"}})


def test_groups() -> None:
    """
    Test all group operations with ObjectId-based identifiers.
    """
    print("=== TEST GROUPS ===")
    reset_test_groups()

    custom_created_at = datetime(2021, 6, 15, 8, 30, tzinfo=timezone.utc)

    # Create a test group with tags.
    group_id = create_group("test_group_1", ["tech", "ai"], created_at=custom_created_at)

    # Test: Retrieve group by ID and verify fields.
    group = get_group_by_id(group_id)
    assert group is not None
    assert group["name"] == "test_group_1"
    assert group["created_at"] == custom_created_at

    # Test: Get all groups and verify it returns a list.
    groups = get_all_groups()
    assert isinstance(groups, list)

    # Test: Add a post to the group and verify.
    add_post(group_id, "test_post_ref")
    group = get_group_by_id(group_id)
    assert "test_post_ref" in group["posts"]

    # Test: Remove a post from the group and verify removal.
    remove_post(group_id, "test_post_ref")
    group = get_group_by_id(group_id)
    assert "test_post_ref" not in group["posts"]

    # Test: Update group information and verify update.
    update_group(group_id, {"name": "test_group_1_updated"})
    group = get_group_by_id(group_id)
    assert group["name"] == "test_group_1_updated"

    # Test: Delete group and verify deletion.
    delete_group(group_id)
    assert get_group_by_id(group_id) is None

    print("✅ test_groups OK")


if __name__ == "__main__":
    # Initialize MongoDB schema before running tests
    setup_mongodb_schema()
    test_groups()
