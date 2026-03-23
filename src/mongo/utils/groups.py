from src.mongo.init import db

# Get the Groups collection from the MongoDB database
collection = db["Groups"]

def create_group(group_id: str, name: str, tags=None, posts=None):
    """
    Create a new group in the database.

    Args:
        group_id (str): Unique identifier for the group
        name (str): The name of the group
        tags (list, optional): List of tags associated with the group. Defaults to empty list.
        posts (list, optional): List of post IDs in the group. Defaults to empty list.

    Returns:
        InsertOneResult: The result of the insert operation
    """
    group = {
        "_id": group_id,
        "name": name,
        "tags": tags or [],
        "posts": posts or []
    }
    return collection.insert_one(group)


def get_group_by_id(group_id: str):
    """Retrieve a group from the database by its group ID."""
    return collection.find_one({"_id": group_id})


def get_all_groups():
    """Retrieve all groups from the database and return as a list."""
    return list(collection.find())


def update_group(group_id: str, updates: dict):
    """
    Update group information in the database.

    Args:
        group_id (str): The ID of the group to update
        updates (dict): Dictionary containing the fields to update

    Returns:
        UpdateResult: The result of the update operation
    """
    return collection.update_one(
        {"_id": group_id},
        {"$set": updates}
    )


def delete_group(group_id: str):
    """Delete a group from the database by its group ID."""
    return collection.delete_one({"_id": group_id})


def add_post(group_id: str, post_id: str):
    """Add a post to a group."""
    return collection.update_one(
        {"_id": group_id},
        {"$addToSet": {"posts": post_id}}
    )


def remove_post(group_id: str, post_id: str):
    """Remove a post from a group."""
    return collection.update_one(
        {"_id": group_id},
        {"$pull": {"posts": post_id}}
    )