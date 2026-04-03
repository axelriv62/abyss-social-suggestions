from src import user_consts as consts
from pymongo import MongoClient

import json
from bson import ObjectId
from pathlib import Path
from src.mongo.utils.time_utils import resolve_created_at
from src.neo4j.utils import reset_db

MANUAL_SEED_FILE = Path(__file__).parent / "custom_data.json"

client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]


def load_manual_seed_file() -> dict:
    """
    Load manual seed data from JSON file.
    Returns an empty structure if file does not exist.
    """
    if not MANUAL_SEED_FILE.exists():
        print(f"[INFO] No manual seed file found at {MANUAL_SEED_FILE}")
        return {
            "groups": [],
            "pages": [],
            "users": [],
            "posts": [],
            "comments": []
        }

    with open(MANUAL_SEED_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return {
        "groups": data.get("groups", []),
        "pages": data.get("pages", []),
        "users": data.get("users", []),
        "posts": data.get("posts", []),
        "comments": data.get("comments", [])
    }


def insert_manual_data(seed_data: dict) -> dict:
    """
    Insert manual JSON seed data into MongoDB and build mappings from JSON IDs
    to Mongo ObjectIds.

    Expected JSON format:
    {
      "groups": [{"id": 1, "name": "...", "tags": [...]}],
      "pages": [{"id": 1, "name": "...", "tags": [...]}],
      "users": [{
        "id": 1,
        "username": "...",
        "email": "...",
        "role": "ADMIN" | "USER",
        "groups": [1, 2],
        "pages": [1],
        "friends": [2],
        "users_banned": [3],
        "password": "$2a$10$8RXzS..jaly50/qzAiCL2uw3yJT7.Eq48alJHXoX6bukzLSEbHZBy"
      }],
      "posts": [{
        "id": 1,
        "author": 1,
        "content": "...",
        "group": 1
      }],
      "comments": [{
        "id": 1,
        "postRef": 1,
        "author": 2,
        "content": "..."
      }]
    }
    """
    group_id_map: dict[int, ObjectId] = {}
    page_id_map: dict[int, ObjectId] = {}
    user_id_map: dict[int, ObjectId] = {}
    post_id_map: dict[int, ObjectId] = {}

    inserted_groups = []
    inserted_pages = []
    inserted_users = []
    inserted_posts = []

    # -----------------
    # Insert Groups
    # -----------------
    groups_to_insert = []
    for group in seed_data["groups"]:
        mongo_doc = {
            "name": group["name"],
            "tags": group.get("tags", []),
            "posts": [],
            "created_at": resolve_created_at(group.get("created_at"))
        }
        groups_to_insert.append((group["id"], mongo_doc))

    if groups_to_insert:
        result = db["Groups"].insert_many([doc for _, doc in groups_to_insert])
        for (json_id, doc), mongo_id in zip(groups_to_insert, result.inserted_ids):
            doc["_id"] = mongo_id
            group_id_map[json_id] = mongo_id
            inserted_groups.append(doc)

    # -----------------
    # Insert Pages
    # -----------------
    pages_to_insert = []
    for page in seed_data["pages"]:
        mongo_doc = {
            "name": page["name"],
            "tags": page.get("tags", []),
            "posts": [],
            "created_at": resolve_created_at(page.get("created_at"))
        }
        pages_to_insert.append((page["id"], mongo_doc))

    if pages_to_insert:
        result = db["Pages"].insert_many([doc for _, doc in pages_to_insert])
        for (json_id, doc), mongo_id in zip(pages_to_insert, result.inserted_ids):
            doc["_id"] = mongo_id
            page_id_map[json_id] = mongo_id
            inserted_pages.append(doc)

    # -----------------
    # Insert Users
    # -----------------
    users_to_insert = []
    for user in seed_data["users"]:
        mongo_doc = {
            "username": user["username"],
            "email": user["email"],
            "friends": [],         # rempli après
            "groups": [],          # rempli après mapping
            "pages": [],           # rempli après mapping
            "role": user.get("role", "USER"),
            "users_banned": [],      # rempli après mapping
            "created_at": resolve_created_at(user.get("created_at")),
            "password": user.get("password", "$2a$10$8RXzS..jaly50/qzAiCL2uw3yJT7.Eq48alJHXoX6bukzLSEbHZBy")
        }
        users_to_insert.append((user["id"], user, mongo_doc))

    if users_to_insert:
        result = db["Users"].insert_many([doc for _, _, doc in users_to_insert])
        for (json_id, original_user, mongo_doc), mongo_id in zip(users_to_insert, result.inserted_ids):
            mongo_doc["_id"] = mongo_id
            user_id_map[json_id] = mongo_id
            inserted_users.append(mongo_doc)

        # Update relational fields now that all users/groups/pages exist
        for json_id, original_user, _ in users_to_insert:
            mongo_user_id = user_id_map[json_id]

            mapped_groups = [group_id_map[g_id] for g_id in original_user.get("groups", []) if g_id in group_id_map]
            mapped_pages = [page_id_map[p_id] for p_id in original_user.get("pages", []) if p_id in page_id_map]
            mapped_friends = [user_id_map[u_id] for u_id in original_user.get("friends", []) if u_id in user_id_map]
            mapped_banned = [user_id_map[u_id] for u_id in original_user.get("users_banned", []) if u_id in user_id_map]

            db["Users"].update_one(
                {"_id": mongo_user_id},
                {
                    "$set": {
                        "groups": mapped_groups,
                        "pages": mapped_pages,
                        "friends": mapped_friends,
                        "users_banned": mapped_banned
                    }
                }
            )

    # Refresh inserted_users with updated fields
    if inserted_users:
        inserted_users = list(db["Users"].find({}))

    # -----------------
    # Insert Posts
    # -----------------
    posts_to_insert = []
    post_group_links = []
    post_page_links = []

    for post in seed_data["posts"]:
        author_id = user_id_map.get(post["author"])
        if not author_id:
            continue

        mongo_doc = {
            "userId": author_id,
            "content": post["content"],
            "comments": [],
            "likes": [],
            "dislikes": [],
            "created_at": resolve_created_at(post.get("created_at"))
        }
        posts_to_insert.append((post["id"], post, mongo_doc))

    if posts_to_insert:
        result = db["Posts"].insert_many([doc for _, _, doc in posts_to_insert])
        for (json_id, original_post, mongo_doc), mongo_id in zip(posts_to_insert, result.inserted_ids):
            mongo_doc["_id"] = mongo_id
            post_id_map[json_id] = mongo_id
            inserted_posts.append(mongo_doc)

            if "group" in original_post and original_post["group"] in group_id_map:
                post_group_links.append((mongo_id, group_id_map[original_post["group"]]))

            if "page" in original_post and original_post["page"] in page_id_map:
                post_page_links.append((mongo_id, page_id_map[original_post["page"]]))

        for post_mongo_id, group_mongo_id in post_group_links:
            db["Groups"].update_one(
                {"_id": group_mongo_id},
                {"$addToSet": {"posts": post_mongo_id}}
            )

        for post_mongo_id, page_mongo_id in post_page_links:
            db["Pages"].update_one(
                {"_id": page_mongo_id},
                {"$addToSet": {"posts": post_mongo_id}}
            )

    # -----------------
    # Insert Comments
    # -----------------
    comments_to_insert = []
    for comment in seed_data["comments"]:
        post_mongo_id = post_id_map.get(comment["postRef"])
        if not post_mongo_id:
            continue

        mongo_doc = {
            "postId": post_mongo_id,
            "content": comment["content"],
            "created_at": resolve_created_at(comment.get("created_at"))
        }

        # Si ton modèle Comment possède aussi author/userId, décommente ceci :
        if "author" in comment and comment["author"] in user_id_map:
            mongo_doc["userId"] = user_id_map[comment["author"]]

        comments_to_insert.append(mongo_doc)

    if comments_to_insert:
        db["Comments"].insert_many(comments_to_insert)

    return {
        "groups": list(db["Groups"].find({})),
        "pages": list(db["Pages"].find({})),
        "users": list(db["Users"].find({})),
        "posts": list(db["Posts"].find({}))
    }

def main() -> None:
    """
    Run the full database reset and sample data generation pipeline.
    """
    print("[INFO] Loading manual seed data...")
    seed_data = load_manual_seed_file()

    print("[INFO] Inserting manual seed data into MongoDB...")
    inserted_data = insert_manual_data(seed_data)

    print("[INFO] Data insertion complete.")


if __name__ == "__main__":
    reset_db()
    main()