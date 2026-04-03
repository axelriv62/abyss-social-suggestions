"""
Initialize MongoDB collections, validators, indexes, and optional seed data.

This script sets up the MongoDB schema for the social-style application, including collections for users, posts, comments, groups, and pages.
It defines JSON schema validators for each collection to enforce data integrity and creates indexes on key fields for efficient querying.
"""

from datetime import datetime, timezone
from src import user_consts as consts
from src.mongo import data

from pymongo import MongoClient, ASCENDING

client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]

# JSON schema for user profiles and relationship references.
users_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["username", "email", "created_at"],
        "properties": {
            "username": {"bsonType": "string"},
            "email": {"bsonType": "string"},
            "profile_picture": {"bsonType": "binData"},
            "role": {
                "bsonType": "string",
                "enum": ["USER", "ADMIN", "BANNED"]
            },
            "friends": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "groups": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "pages": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "users_banned": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "created_at": {"bsonType": "date"}
        }
    }
}

# JSON schema for posts authored by a user.
posts_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["userId", "content", "created_at"],
        "properties": {
            "userId": {"bsonType": "objectId"},
            "content": {"bsonType": "string"},
            "image": {"bsonType": "binData"},
            "likes": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "dislikes": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "created_at": {"bsonType": "date"}
        }
    }
}

# JSON schema for comments attached to a post.
comments_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["postId", "content", "created_at"],
        "properties": {
            "postId": {"bsonType": "objectId"},
            "content": {"bsonType": "string"},
            "created_at": {"bsonType": "date"}
        }
    }
}

# JSON schema for group metadata and linked posts.
groups_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["name", "tags", "posts", "created_at"],
        "properties": {
            "name": {"bsonType": "string"},
            "tags": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            },
            "posts": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "created_at": {"bsonType": "date"}
        }
    }
}

# JSON schema for page metadata and linked posts.
pages_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["name", "tags", "posts", "created_at"],
        "properties": {
            "name": {"bsonType": "string"},
            "tags": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            },
            "posts": {
                "bsonType": "array",
                "items": {"bsonType": "objectId"}
            },
            "created_at": {"bsonType": "date"}
        }
    }
}


def create_collection_if_not_exists(collection_name: str, validator: dict) -> None:
    """
    Create a collection with schema validation only if it does not exist yet.
    If the collection already exists, refresh its validator to keep schema in sync.
    :param collection_name: The name of the collection to create (string).
    :param validator: The JSON schema validator to apply to the collection (dict).
    """
    if collection_name not in db.list_collection_names():
        db.create_collection(collection_name, validator=validator)
        print(f"Collection '{collection_name}' created.")
    else:
        db.command({
            "collMod": collection_name,
            "validator": validator,
            "validationLevel": "strict"
        })
        print(f"Collection '{collection_name}' already exists. Validator updated.")


def backfill_created_at() -> None:
    """
    Ensure existing documents have `created_at` before strict validation is enforced.
    """
    now = datetime.now(timezone.utc)
    for collection_name in ["Users", "Posts", "Comments", "Groups", "Pages"]:
        db[collection_name].update_many(
            {"created_at": {"$exists": False}},
            {"$set": {"created_at": now}}
        )


def create_indexes() -> None:
    """
    Create query-oriented indexes for the main lookup fields in each collection.
    """
    db["Users"].create_index([("username", ASCENDING)])
    db["Users"].create_index([("email", ASCENDING)])

    db["Posts"].create_index([("userId", ASCENDING)])

    db["Comments"].create_index([("postId", ASCENDING)])

    db["Groups"].create_index([("name", ASCENDING)])
    db["Groups"].create_index([("tags", ASCENDING)])

    db["Pages"].create_index([("name", ASCENDING)])
    db["Pages"].create_index([("tags", ASCENDING)])

    print("Indexes created.")


def seed_random_data() -> None:
    """
    Populate the database with randomized sample data from src.mongo.data.
    """
    data.main()


def setup_mongodb_schema(seed_random_data_enabled: bool = False) -> None:
    """
    Provision collections and indexes, then optionally seed randomized data.
    :param seed_random_data_enabled: Whether to run the data seeding process after setup (bool, default False).
    """
    create_collection_if_not_exists("Users", users_validator)
    create_collection_if_not_exists("Posts", posts_validator)
    create_collection_if_not_exists("Comments", comments_validator)
    create_collection_if_not_exists("Groups", groups_validator)
    create_collection_if_not_exists("Pages", pages_validator)

    backfill_created_at()

    create_indexes()
    print(f"MongoDB schema setup completed for database '{consts.MONGO_DB}'.")

    if seed_random_data_enabled:
        print("Seeding randomized data...")
        seed_random_data()


if __name__ == "__main__":
    try:
        setup_mongodb_schema(seed_random_data_enabled=True)
    finally:
        client.close()
        print("MongoDB connection closed.")
