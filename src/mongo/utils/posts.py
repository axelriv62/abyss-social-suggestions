"""
This module provides utility functions for managing posts in a MongoDB database.
This includes functions to create, retrieve, update, and delete posts, as well as to get posts by user ID.
"""

from src.mongo.init import db
from datetime import datetime

from bson import ObjectId
from src.mongo.utils.time_utils import resolve_created_at

# Get the Posts collection from the MongoDB database
collection = db["Posts"]


def create_post(user_id, content: str, created_at: datetime | str | None = None):
    """
    Create a new post in the database.
    :param user_id: The ID of the user who created the post (string).
    :param content: The content/text of the post (string).
    :return: The inserted post ID (ObjectId).
    """
    post = {
        "userId": user_id,
        "content": content,
        "created_at": resolve_created_at(created_at)
    }
    result = collection.insert_one(post)
    return result.inserted_id


def get_post_by_id(post_id: str) -> dict:
    """
    Retrieve a post from the database by its post ID.
    :param post_id: Unique identifier for the post (string).
    :return: The post document if found, otherwise None (dict).
    """
    return collection.find_one({"_id": ObjectId(post_id) if isinstance(post_id, str) else post_id})


def get_all_posts() -> list:
    """
    Retrieve all posts from the database and return as a list.
    :return: A list of all post documents in the database (list).
    """
    return list(collection.find())


def get_posts_by_user(user_id: str) -> list:
    """
    Retrieve all posts created by a specific user.
    :param user_id: The ID of the user whose posts to retrieve (string).
    :return: A list of post documents that belong to the specified user (list).
    """
    return list(collection.find({"userId": user_id}))


def update_post(post_id: str, updates: dict) -> dict:
    """
    Update post information in the database.
    :param post_id: Identifier for the post to update (string).
    :param updates: A dictionary containing the fields to update (dict).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(post_id) if isinstance(post_id, str) else post_id},
        {"$set": updates}
    )


def delete_post(post_id: str):
    """
    Delete a post from the database by its post ID.
    :param post_id: Identifier for the post to delete (string).
    :return: The result of the delete operation (dict).
    """
    return collection.delete_one({"_id": ObjectId(post_id) if isinstance(post_id, str) else post_id})