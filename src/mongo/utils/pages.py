"""
This module provides utility functions for managing pages in the MongoDB database.
This includes functions to create, retrieve, update, and delete pages, as well as to add and remove posts from pages.
"""

from src.mongo.init import db
from datetime import datetime

from bson import ObjectId
from src.mongo.utils.time_utils import resolve_created_at

# Get the Pages collection from the MongoDB database
collection = db["Pages"]


def create_page(name: str, tags = None, posts = None, created_at: datetime | str | None = None) -> str:
    """
    Create a new page in the database.
    :param name: The name of the page (string).
    :param tags: List of tags associated with the page (list, optional).
    :param posts: List of post IDs on the page (list, optional).
    :return: The result of the insert operation (InsertOneResult).
    """
    page = {
        "name": name,
        "tags": tags or [],
        "posts": posts or [],
        "created_at": resolve_created_at(created_at)
    }
    result = collection.insert_one(page)
    return result.inserted_id


def get_page_by_id(page_id: str) -> dict:
    """
    Retrieve a page from the database by its page ID.
    :param page_id: Identifier for the page (string).
    :return: The page document if found, otherwise None.
    """
    return collection.find_one({"_id": ObjectId(page_id) if isinstance(page_id, str) else page_id})


def get_all_pages() -> list:
    """
    Retrieve all pages from the database and return as a list.
    :return: A list of all page documents in the database.
    """
    return list(collection.find())


def update_page(page_id: str, updates: dict) -> dict:
    """
    Update page information in the database.
    :param page_id: Identifier for the page to update (string).
    :param updates: A dictionary containing the fields to update (dict).
    :return: The result of the update operation (UpdateResult).
    """
    return collection.update_one(
        {"_id": ObjectId(page_id) if isinstance(page_id, str) else page_id},
        {"$set": updates}
    )


def delete_page(page_id: str) -> dict:
    """
    Delete a page from the database by its page ID.
    :param page_id: Identifier for the page (string).
    :return: The result of the delete operation (DeleteResult).
    """
    return collection.delete_one({"_id": page_id})


def add_post(page_id: str, post_id: str) -> dict:
    """
    Add a post to a page.
    :param page_id: Identifier for the page (string).
    :param post_id: Identifier for the post (string).
    :return: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(page_id) if isinstance(page_id, str) else page_id},
        {"$addToSet": {"posts": post_id}}
    )


def remove_post(page_id: str, post_id: str) -> dict:
    """
    Remove a post from a page.
    :param page_id: Identifier for the page (string).
    :param post_id: Identifier for the post (string).
    :returns: The result of the update operation (dict).
    """
    return collection.update_one(
        {"_id": ObjectId(page_id) if isinstance(page_id, str) else page_id},
        {"$pull": {"posts": post_id}}
    )
