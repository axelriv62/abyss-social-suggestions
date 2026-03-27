"""
This module provides utility functions for managing comments in the MongoDB database.
This includes functions to create, retrieve, update, and delete comments, as well as to get comments by post ID.
"""

from src.mongo.init import db
from src.mongo.utils.time_utils import resolve_created_at

from bson import ObjectId
from datetime import datetime

# Get the Comments collection from the MongoDB database
collection = db["Comments"]


def create_comment(post_id: str, content: str, created_at: datetime | str | None = None) -> str:
    """
    Create a new comment in the database.
    :param post_id: Identifier for the post this comment belongs to (string).
    :param content: The content of the comment (string).
    :return: The inserted comment ID (ObjectId).
    """
    comment = {
        "postId": post_id,
        "content": content,
        "created_at": resolve_created_at(created_at)
    }
    result = collection.insert_one(comment)
    return result.inserted_id


def get_comment_by_id(comment_id: str) -> dict:
    """
    Retrieve a comment from the database by its comment ID.
    :param comment_id: Identifier for the comment (string).
    :return: The comment document if found, otherwise None.
    """
    return collection.find_one({"_id": ObjectId(comment_id) if isinstance(comment_id, str) else comment_id})


def get_all_comments() -> list:
    """
    Retrieve all comments from the database and return as a list.
    :return: A list of all comment documents in the database.
    """
    return list(collection.find())


def get_comments_by_post(post_id: str) -> list:
    """
    Retrieve all comments associated with a specific post.
    :param post_id: Identifier for the post (string).
    :return: A list of comment documents that belong to the specified post (list).
    """
    return list(collection.find({"postId": ObjectId(post_id)}))


def update_comment(comment_id: str, updates: dict) -> dict:
    """
    Update comment information in the database.
    :param comment_id: Identifier for the comment to update (string).
    :param updates: A dictionary containing the fields to update (dict).
    :return: The result of the update operation (UpdateResult).
    """
    return collection.update_one(
        {"_id": ObjectId(comment_id) if isinstance(comment_id, str) else comment_id},
        {"$set": updates}
    )


def delete_comment(comment_id: str) -> dict:
    """
    Delete a comment from the database by its comment ID.
    :param comment_id: Identifier for the comment to delete (string).
    :return: The result of the delete operation (DeleteResult).
    """
    return collection.delete_one({"_id": ObjectId(comment_id) if isinstance(comment_id, str) else comment_id})