from src.mongo.init import db

# Get the Users collection from the MongoDB database
collection = db["Users"]

def create_user(user_id: str, username: str, email: str, friends=None, groups=None, pages=None):
    """
    Create a new user in the database.

    Args:
        user_id (str): Unique identifier for the user
        username (str): The username of the user
        email (str): The email address of the user
        friends (list, optional): List of friend user IDs. Defaults to empty list.
        groups (list, optional): List of group IDs the user belongs to. Defaults to empty list.
        pages (list, optional): List of page IDs the user follows. Defaults to empty list.

    Returns:
        InsertOneResult: The result of the insert operation
    """
    user = {
        "_id": user_id,
        "username": username,
        "email": email,
        "friends": friends or [],
        "groups": groups or [],
        "pages": pages or []
    }
    return collection.insert_one(user)


def get_user_by_id(user_id: str):
    """Retrieve a user from the database by their user ID."""
    return collection.find_one({"_id": user_id})


def get_all_users():
    """Retrieve all users from the database and return as a list."""
    return list(collection.find())


def update_user(user_id: str, updates: dict):
    """
    Update user information in the database.

    Args:
        user_id (str): The ID of the user to update
        updates (dict): Dictionary containing the fields to update

    Returns:
        UpdateResult: The result of the update operation
    """
    return collection.update_one(
        {"_id": user_id},
        {"$set": updates}
    )


def delete_user(user_id: str):
    """Delete a user from the database by their user ID."""
    return collection.delete_one({"_id": user_id})



def add_friend(user_id: str, friend_id: str):
    """Add a friend to a user's friend list."""
    return collection.update_one(
        {"_id": user_id},
        {"$addToSet": {"friends": friend_id}}
    )


def remove_friend(user_id: str, friend_id: str):
    """Remove a friend from a user's friend list."""
    return collection.update_one(
        {"_id": user_id},
        {"$pull": {"friends": friend_id}}
    )


def add_group(user_id: str, group_id: str):
    """Add a user to a group."""
    return collection.update_one(
        {"_id": user_id},
        {"$addToSet": {"groups": group_id}}
    )


def remove_group(user_id: str, group_id: str):
    """Remove a user from a group."""
    return collection.update_one(
        {"_id": user_id},
        {"$pull": {"groups": group_id}}
    )


def add_page(user_id: str, page_id: str):
    """Follow a page."""
    return collection.update_one(
        {"_id": user_id},
        {"$addToSet": {"pages": page_id}}
    )


def remove_page(user_id: str, page_id: str):
    """Unfollow a page."""
    return collection.update_one(
        {"_id": user_id},
        {"$pull": {"pages": page_id}}
    )