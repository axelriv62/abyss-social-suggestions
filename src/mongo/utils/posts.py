from src.mongo.init import db

# Get the Posts collection from the MongoDB database
collection = db["Posts"]

def create_post(post_id: str, id_user: str, content: str):
    """
    Create a new post in the database.

    Args:
        post_id (str): Unique identifier for the post
        id_user (str): The ID of the user who created the post
        content (str): The content/text of the post

    Returns:
        InsertOneResult: The result of the insert operation
    """
    post = {
        "_id": post_id,
        "userId": id_user,
        "content": content
    }
    return collection.insert_one(post)


def get_post_by_id(post_id: str):
    """Retrieve a post from the database by its post ID."""
    return collection.find_one({"_id": post_id})


def get_all_posts():
    """Retrieve all posts from the database and return as a list."""
    return list(collection.find())


def get_posts_by_user(id_user: str):
    """Retrieve all posts created by a specific user."""
    return list(collection.find({"userId": id_user}))


def update_post(post_id: str, updates: dict):
    """
    Update post information in the database.

    Args:
        post_id (str): The ID of the post to update
        updates (dict): Dictionary containing the fields to update

    Returns:
        UpdateResult: The result of the update operation
    """
    return collection.update_one(
        {"_id": post_id},
        {"$set": updates}
    )


def delete_post(post_id: str):
    """Delete a post from the database by its post ID."""
    return collection.delete_one({"_id": post_id})