from src.mongo.init import db

# Get the Pages collection from the MongoDB database
collection = db["Pages"]

def create_page(page_id: str, name: str, tags=None, posts=None):
    """
    Create a new page in the database.

    Args:
        page_id (str): Unique identifier for the page
        name (str): The name of the page
        tags (list, optional): List of tags associated with the page. Defaults to empty list.
        posts (list, optional): List of post IDs on the page. Defaults to empty list.

    Returns:
        InsertOneResult: The result of the insert operation
    """
    page = {
        "_id": page_id,
        "name": name,
        "tags": tags or [],
        "posts": posts or []
    }
    return collection.insert_one(page)


def get_page_by_id(page_id: str):
    """Retrieve a page from the database by its page ID."""
    return collection.find_one({"_id": page_id})


def get_all_pages():
    """Retrieve all pages from the database and return as a list."""
    return list(collection.find())


def update_page(page_id: str, updates: dict):
    """
    Update page information in the database.

    Args:
        page_id (str): The ID of the page to update
        updates (dict): Dictionary containing the fields to update

    Returns:
        UpdateResult: The result of the update operation
    """
    return collection.update_one(
        {"_id": page_id},
        {"$set": updates}
    )


def delete_page(page_id: str):
    """Delete a page from the database by its page ID."""
    return collection.delete_one({"_id": page_id})


def add_post(page_id: str, post_id: str):
    """Add a post to a page."""
    return collection.update_one(
        {"_id": page_id},
        {"$addToSet": {"posts": post_id}}
    )


def remove_post(page_id: str, post_id: str):
    """Remove a post from a page."""
    return collection.update_one(
        {"_id": page_id},
        {"$pull": {"posts": post_id}}
    )