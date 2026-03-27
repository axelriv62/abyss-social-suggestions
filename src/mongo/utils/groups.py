"""
This module provides utility functions for managing groups in the MongoDB database.
This includes functions to create, retrieve, update, and delete groups, as well as to add and remove posts from groups.
"""

from src.mongo.init import db
from datetime import datetime

from bson import ObjectId
from src.mongo.utils.time_utils import resolve_created_at

# Get the Groups collection from the MongoDB database
collection = db["Groups"]


def create_group(name: str, tags=None, posts=None, created_at: datetime | str | None = None) -> str:
    """
    Create a new group in the database.
    :param name: The name of the group (string).
    :param tags: List of tags associated with the group (list, optional).
    :param posts: List of post IDs in the group (list, optional).
    :param created_at: Custom creation time for the group (datetime, string, or None, optional).
    :return: The identifier of the newly created group (string).
    """
    group = {
        "name": name,
        "tags": tags or [],
        "posts": posts or [],
        "created_at": resolve_created_at(created_at)
    }
    result = collection.insert_one(group)
    return result.inserted_id


def get_group_by_id(group_id: str) -> dict:
    """
    Retrieve a group from the database by its group ID.
    :param group_id: Identifier for the group (string).
    :return: The group document if found, otherwise None (dict).
    """
    return collection.find_one({"_id": ObjectId(group_id) if isinstance(group_id, str) else group_id})


def get_all_groups() -> list:
    """
    Retrieve all groups from the database and return as a list.
    :return: A list of all group documents in the database (list).
    """
    return list(collection.find())


def update_group(group_id: str, updates: dict) -> dict:
    """
    Update group information in the database.
    :param group_id: Identifier for the group to update (string).
    :param updates: A dictionary containing the fields to update (dict).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(group_id) if isinstance(group_id, str) else group_id},
        {"$set": updates}
    )


def delete_group(group_id: str) -> dict:
    """
    Delete a group from the database by its group ID.
    :param group_id: Identifier for the group (string).
    :return: The result of the delete operation (dict).
    """
    return collection.delete_one({"_id": ObjectId(group_id) if isinstance(group_id, str) else group_id})


def add_post(group_id: str, post_id: str) -> dict:
    """
    Add a post to a group.
    :param group_id: Identifier for the group (string).
    :param post_id: Identifier for the post to add (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(group_id) if isinstance(group_id, str) else group_id},
        {"$addToSet": {"posts": post_id}}
    )


def remove_post(group_id: str, post_id: str) -> dict:
    """
    Remove a post from a group.
    :param group_id: Identifier for the group (string).
    :param post_id: Identifier for the post to remove (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(group_id) if isinstance(group_id, str) else group_id},
        {"$pull": {"posts": post_id}}
    )
