from src.mongo.init import db

# Get the Comments collection from the MongoDB database
collection = db["Comments"]

def create_comment(comment_id: str, post_id: str, content: str):
    """
    Create a new comment in the database.

    Args:
        comment_id (str): Unique identifier for the comment
        post_id (str): The ID of the post this comment belongs to
        content (str): The content/text of the comment

    Returns:
        InsertOneResult: The result of the insert operation
    """
    comment = {
        "_id": comment_id,
        "postId": post_id,
        "content": content
    }
    return collection.insert_one(comment)


def get_comment_by_id(comment_id: str):
    """Retrieve a comment from the database by its comment ID."""
    return collection.find_one({"_id": comment_id})


def get_all_comments():
    """Retrieve all comments from the database and return as a list."""
    return list(collection.find())


def get_comments_by_post(post_id: str):
    """Retrieve all comments associated with a specific post."""
    return list(collection.find({"postId": post_id}))


def update_comment(comment_id: str, updates: dict):
    """
    Update comment information in the database.

    Args:
        comment_id (str): The ID of the comment to update
        updates (dict): Dictionary containing the fields to update

    Returns:
        UpdateResult: The result of the update operation
    """
    return collection.update_one(
        {"_id": comment_id},
        {"$set": updates}
    )


def delete_comment(comment_id: str):
    """Delete a comment from the database by its comment ID."""
    return collection.delete_one({"_id": comment_id})