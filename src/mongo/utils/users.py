"""
This module provides utility functions for managing user data in a MongoDB database.
This includes functions to create, retrieve, update, and delete users, as well as to manage friendships, group memberships, and page follows.
"""

from src.mongo.init import db
from datetime import datetime

from bson import ObjectId
from src.mongo.utils.time_utils import resolve_created_at

# Get the Users collection from the MongoDB database
collection = db["Users"]


def create_user(username: str, email: str, role="USER", friends = None, groups = None, pages = None, usersBanned = None, created_at: datetime | str | None = None) -> str:
    """
    Create a new user in the database.
    :param username: The username of the user (string).
    :param email: The email address of the user (string).
    :param role: The role of the user (string, default "USER").
    :param friends: List of friend user IDs (list, optional).
    :param groups: List of group IDs the user belongs to (list, optional).
    :param pages: List of page IDs the user follows (list, optional).
    :param usersBanned: List of user IDs that this user has banned (list, optional).
    :param created_at: Custom creation timestamp (datetime or ISO-8601 string, optional).
    :return: The identifier of the newly created user (string).
    """
    user = {
        "username": username,
        "email": email,
        "role": role,
        "friends": friends or [],
        "groups": groups or [],
        "pages": pages or [],
        "users_banned": usersBanned or [],
        "created_at": resolve_created_at(created_at)
    }
    result = collection.insert_one(user)
    return result.inserted_id


def get_user_by_id(user_id: str) -> dict:
    """
    Retrieve a user from the database by their user ID.
    :param user_id: Unique identifier for the user.
    :return: The user document if found, otherwise None.
    """
    return collection.find_one({"_id": ObjectId(user_id) if isinstance(user_id, str) else user_id})


def get_user_by_username(username: str) -> dict:
    """
    Retrieve a user from the database by their username (case-insensitive).
    :param username: The username of the user to retrieve (string).
    :return: The user document if found, otherwise None (dict).
    """
    return collection.find_one({"username": {"$regex": f"^{username}$", "$options": "i"}})


def get_all_users() -> list:
    """
    Retrieve all users from the database and return as a list.
    :return: A list of all user documents in the database.
    """
    return list(collection.find())


def update_user(user_id: str, updates: dict) -> dict:
    """
    Update user information in the database.
    :param user_id: Identifier for the user to update (string).
    :param updates: A dictionary containing the fields to update (dict).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(user_id) if isinstance(user_id, str) else user_id},
        {"$set": updates}
    )


def delete_user(user_id: str) -> dict:
    """
    Delete a user from the database by their user ID.
    :param user_id: Identifier for the user (string).
    :return: The result of the delete operation (dict).
    """
    return collection.delete_one({"_id": user_id})


def add_friend(user_id: str, friend_id: str) -> dict:
    """
    Add a friend to a user's friend list.
    :param user_id: Identifier for the user (string).
    :param friend_id: Identifier for the friend to add (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": user_id},
        {"$addToSet": {"friends": friend_id}}
    )


def remove_friend(user_id: str, friend_id: str) -> dict:
    """
    Remove a friend from a user's friend list.
    :param user_id: Identifier for the user (string).
    :param friend_id: Identifier for the friend to remove (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": user_id},
        {"$pull": {"friends": friend_id}}
    )


def add_group(user_id: str, group_id: str) -> dict:
    """
    Add a user to a group.
    :param user_id: Identifier for the user (string).
    :param group_id: Identifier for the group to add (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": user_id},
        {"$addToSet": {"groups": group_id}}
    )


def remove_group(user_id: str, group_id: str) -> dict:
    """
    Remove a user from a group.
    :param user_id: Identifier for the user (string).
    :param group_id: Identifier for the group to remove (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": user_id},
        {"$pull": {"groups": group_id}}
    )


def add_page(user_id: str, page_id: str) -> dict:
    """
    Follow a page.
    :param user_id: Identifier for the user (string).
    :param page_id: Identifier for the page to follow (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": user_id},
        {"$addToSet": {"pages": page_id}}
    )


def remove_page(user_id: str, page_id: str) -> dict:
    """
    Unfollow a page.
    :param user_id: Identifier for the user (string).
    :param page_id: Identifier for the page to unfollow (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": user_id},
        {"$pull": {"pages": page_id}}
    )
