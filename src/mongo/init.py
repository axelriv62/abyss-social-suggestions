from pymongo import MongoClient, ASCENDING
from src import user_consts as consts

client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]

users_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["username", "email", "friends", "groups", "pages"],
        "properties": {
            "username": {"bsonType": "string"},
            "email": {"bsonType": "string"},
            "friends": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            },
            "groups": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            },
            "pages": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            }
        }
    }
}

posts_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["idUser", "content"],
        "properties": {
            "idUser": {"bsonType": "string"},
            "content": {"bsonType": "string"}
        }
    }
}

comments_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["postId", "content"],
        "properties": {
            "postId": {"bsonType": "string"},
            "content": {"bsonType": "string"}
        }
    }
}

groups_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["name", "tags", "posts"],
        "properties": {
            "name": {"bsonType": "string"},
            "tags": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            },
            "posts": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            }
        }
    }
}

pages_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["name", "tags", "posts"],
        "properties": {
            "name": {"bsonType": "string"},
            "tags": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            },
            "posts": {
                "bsonType": "array",
                "items": {"bsonType": "string"}
            }
        }
    }
}


def create_collection_if_not_exists(collection_name: str, validator: dict) -> None:
    if collection_name not in db.list_collection_names():
        db.create_collection(collection_name, validator=validator)
        print(f"Collection '{collection_name}' created.")
    else:
        print(f"Collection '{collection_name}' already exists.")


def create_indexes() -> None:
    db["Users"].create_index([("username", ASCENDING)])
    db["Users"].create_index([("email", ASCENDING)])

    db["Posts"].create_index([("idUser", ASCENDING)])

    db["Comments"].create_index([("postId", ASCENDING)])

    db["Groups"].create_index([("name", ASCENDING)])
    db["Groups"].create_index([("tags", ASCENDING)])

    db["Pages"].create_index([("name", ASCENDING)])
    db["Pages"].create_index([("tags", ASCENDING)])

    print("Indexes created.")


def seed_random_data() -> None:
    """Populate the database with randomized sample data from src.mongo.data."""
    from src.mongo import data

    data.main()


def setup_mongodb_schema(seed_random_data_enabled: bool = False) -> None:
    create_collection_if_not_exists("Users", users_validator)
    create_collection_if_not_exists("Posts", posts_validator)
    create_collection_if_not_exists("Comments", comments_validator)
    create_collection_if_not_exists("Groups", groups_validator)
    create_collection_if_not_exists("Pages", pages_validator)

    create_indexes()
    print(f"MongoDB schema setup completed for database '{consts.MONGO_DB}'.")

    if seed_random_data_enabled:
        print("Seeding randomized data...")
        seed_random_data()


if __name__ == "__main__":
    setup_mongodb_schema(seed_random_data_enabled=True)
