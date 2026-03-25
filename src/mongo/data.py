"""
Generate and seed sample MongoDB data for the social-style collections.

This script resets the target collections, loads manual seed data from JSON,
then generates additional randomized users, groups, pages, posts, and comments
for local development/testing.
"""

from src import user_consts as consts

from faker import Faker
from pymongo import MongoClient
from bson import ObjectId
from pathlib import Path
import json
import random

client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]

fake = Faker()

MANUAL_SEED_FILE = Path(__file__).parent / "custom_data.json"

def reset_db() -> None:
    """
    Remove all documents from Users, Groups, Pages, Posts, and Comments.
    """
    db["Users"].delete_many({})
    db["Groups"].delete_many({})
    db["Pages"].delete_many({})
    db["Posts"].delete_many({})
    db["Comments"].delete_many({})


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
        "usersBanned": [3]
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
            "posts": []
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
            "posts": []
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
            "usersBanned": []      # rempli après mapping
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
            mapped_banned = [user_id_map[u_id] for u_id in original_user.get("usersBanned", []) if u_id in user_id_map]

            db["Users"].update_one(
                {"_id": mongo_user_id},
                {
                    "$set": {
                        "groups": mapped_groups,
                        "pages": mapped_pages,
                        "friends": mapped_friends,
                        "usersBanned": mapped_banned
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
            "content": post["content"]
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
            "content": comment["content"]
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


def generate_groups(existing_groups: list[dict]) -> list[dict]:
    """
    Create and insert randomized groups.
    Returns all groups (existing + generated).
    """
    groups = []

    common_tags = [
        "plongee", "mediterranee", "epave", "faune",
        "photo", "apnee", "exploration", "profondeur",
        "securite", "materiel"
    ]

    for _ in range(consts.NB_GROUPS):
        groups.append({
            "name": f"{fake.word().capitalize()} Divers",
            "tags": random.sample(common_tags, k=4),
            "posts": []
        })

    if groups:
        result = db["Groups"].insert_many(groups)
        for doc, mongo_id in zip(groups, result.inserted_ids):
            doc["_id"] = mongo_id

    return existing_groups + groups


def generate_pages(existing_pages: list[dict]) -> list[dict]:
    """
    Create and insert randomized pages.
    Returns all pages (existing + generated).
    """
    pages = []

    common_tags = [
        "plongee", "mediterranee", "epave", "faune",
        "photo", "apnee", "exploration", "profondeur",
        "securite", "materiel"
    ]

    for _ in range(consts.NB_PAGES):
        pages.append({
            "name": f"{fake.word().capitalize()} Blue",
            "tags": random.sample(common_tags, k=4),
            "posts": []
        })

    if pages:
        result = db["Pages"].insert_many(pages)
        for doc, mongo_id in zip(pages, result.inserted_ids):
            doc["_id"] = mongo_id

    return existing_pages + pages


def generate_users(groups: list[dict], pages: list[dict], existing_users: list[dict]) -> list[dict]:
    """
    Create and insert randomized users with memberships and friend links.
    Returns all users (existing + generated).
    """
    users = []

    group_ids = [g["_id"] for g in groups]
    page_ids = [p["_id"] for p in pages]

    for _ in range(consts.NB_USERS):
        max_groups = min(len(group_ids), 4)
        max_pages = min(len(page_ids), 4)

        user_groups = random.sample(group_ids, k=random.randint(1, max_groups)) if group_ids else []
        user_pages = random.sample(page_ids, k=random.randint(1, max_pages)) if page_ids else []

        users.append({
            "username": fake.user_name(),
            "email": fake.email(),
            "friends": [],
            "groups": user_groups,
            "pages": user_pages,
            "role": "ADMIN" if random.random() < 0.2 else "USER",
            "usersBanned": []
        })

    if users:
        result = db["Users"].insert_many(users)
        for doc, mongo_id in zip(users, result.inserted_ids):
            doc["_id"] = mongo_id

    all_users = existing_users + users

    for user in all_users:
        possible_friends = [u["_id"] for u in all_users if u["_id"] != user["_id"]]
        if not possible_friends:
            continue

        nb_friends = min(len(possible_friends), random.randint(1, 5))
        friends = random.sample(possible_friends, k=nb_friends)

        db["Users"].update_one(
            {"_id": user["_id"]},
            {"$set": {"friends": friends}}
        )

    return list(db["Users"].find({}))


def generate_posts(users: list[dict], groups: list[dict], pages: list[dict], existing_posts: list[dict]) -> list[dict]:
    """
    Create and insert randomized posts, then attach each post to a group or page.
    Returns all posts (existing + generated).
    """
    posts = []

    for _ in range(consts.NB_POSTS):
        user = random.choice(users)

        posts.append({
            "userId": user["_id"],
            "content": fake.sentence(nb_words=12)
        })

    if posts:
        result = db["Posts"].insert_many(posts)
        for doc, mongo_id in zip(posts, result.inserted_ids):
            doc["_id"] = mongo_id

    for post in posts:
        if random.random() < 0.5 and groups:
            group = random.choice(groups)
            db["Groups"].update_one(
                {"_id": group["_id"]},
                {"$addToSet": {"posts": post["_id"]}}
            )
        elif pages:
            page = random.choice(pages)
            db["Pages"].update_one(
                {"_id": page["_id"]},
                {"$addToSet": {"posts": post["_id"]}}
            )

    return existing_posts + posts


def generate_comments(posts: list[dict], users: list[dict]) -> None:
    """
    Create and insert randomized comments linked to existing posts.
    """
    comments = []

    if not posts:
        return

    for _ in range(consts.NB_COMMENTS):
        post = random.choice(posts)
        author = random.choice(users)

        comments.append({
            "postId": post["_id"],
            "content": fake.sentence(nb_words=10),
            "userId": author["_id"]
        })

    if comments:
        db["Comments"].insert_many(comments)


def main() -> None:
    """
    Run the full database reset and sample data generation pipeline.
    """
    print("Reset DB...")
    reset_db()

    print("Loading manual seed data...")
    seed_data = load_manual_seed_file()

    print("Inserting manual data...")
    inserted = insert_manual_data(seed_data)

    print("Generating groups...")
    groups = generate_groups(inserted["groups"])

    print("Generating pages...")
    pages = generate_pages(inserted["pages"])

    print("Generating users...")
    users = generate_users(groups, pages, inserted["users"])

    print("Generating posts...")
    posts = generate_posts(users, groups, pages, inserted["posts"])

    print("Generating comments...")
    generate_comments(posts, users)

    print("Data generation complete")


if __name__ == "__main__":
    main()