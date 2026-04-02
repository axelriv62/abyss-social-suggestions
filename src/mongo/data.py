"""
Generate and seed sample MongoDB data for the social-style collections.

This script resets the target collections and generates randomized users,
groups, pages, posts, and comments for local development/testing.
"""

from src import user_consts as consts

from faker import Faker
from pymongo import MongoClient
import random
from datetime import datetime
from src.mongo.utils.time_utils import resolve_created_at

client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]

fake = Faker()


def reset_db() -> None:
    """
    Remove all documents from Users, Groups, Pages, Posts, and Comments.
    """
    db["Users"].delete_many({})
    db["Groups"].delete_many({})
    db["Pages"].delete_many({})
    db["Posts"].delete_many({})
    db["Comments"].delete_many({})


def generate_groups(created_at: datetime | str | None = None) -> list[dict]:
    """
    Create and insert randomized groups.
    :returns: Inserted group documents (list of dicts).
    """
    groups = []
    for i in range(consts.NB_GROUPS):
        groups.append({
            "name": fake.word(),
            "tags": [fake.word(), fake.word()],
            "posts": [],
            "created_at": resolve_created_at(created_at)
        })
    result = db["Groups"].insert_many(groups)

    # Add the generated IDs to the objects
    for doc, id in zip(groups, result.inserted_ids):
        doc["_id"] = id

    return groups


def generate_pages(created_at: datetime | str | None = None) -> list[dict]:
    """
    Create and insert randomized pages.
    :returns: Inserted page documents (list of dicts).
    """
    pages = []
    for i in range(consts.NB_PAGES):
        pages.append({
            "name": fake.word(),
            "tags": [fake.word(), fake.word()],
            "posts": [],
            "created_at": resolve_created_at(created_at)
        })
    result = db["Pages"].insert_many(pages)

    # Add the generated IDs to the objects
    for doc, id in zip(pages, result.inserted_ids):
        doc["_id"] = id

    return pages


def generate_users(groups, pages, created_at: datetime | str | None = None) -> list[dict]:
    """
    Create and insert randomized users with memberships and friend links.
    :param groups: Available groups to link users to (list of dicts).
    :param pages: Available pages to link users to (list of dicts).
    :returns: Inserted user documents (list of dicts).
    """
    users = []

    for i in range(consts.NB_USERS):
        user_groups = random.sample(
            [g["_id"] for g in groups],
            k=random.randint(1, 3)
        )

        user_pages = random.sample(
            [p["_id"] for p in pages],
            k=random.randint(1, 3)
        )

        users.append({
            "username": fake.user_name(),
            "email": fake.email(),
            "friends": [],
            "groups": user_groups,
            "pages": user_pages,
            "role": "ADMIN" if random.random() < 0.2 else "USER",
            "users_banned": [],
            "created_at": resolve_created_at(created_at)
        })

    result = db["Users"].insert_many(users)

    # Add the generated IDs to the objects
    for doc, id in zip(users, result.inserted_ids):
        doc["_id"] = id

    for user in users:
        # Build a friend list excluding the current user.
        possible_friends = [u["_id"] for u in users if u["_id"] != user["_id"]]

        friends = random.sample(
            possible_friends,
            k=random.randint(2, 5)
        )

        banned = random.sample(
            [u["_id"] for u in users if u["_id"] != user["_id"] and u["_id"] not in friends],
            k=random.randint(0, 2)
        )

        db["Users"].update_one(
            {"_id": user["_id"]},
            {"$set": {"friends": friends}}
        )
        db["Users"].update_one(
            {"_id": user["_id"]},
            {"$set": {"users_banned": banned}}
        )

    return users


def generate_posts(users, groups, pages, created_at: datetime | str | None = None) -> list[dict]:
    """
    Create and insert randomized posts, then attach each post to a group or page.
    :param users: Available users to link posts to (list of dicts).
    :param groups: Available groups to link posts to (list of dicts).
    :param pages: Available pages to link posts to (list of dicts).
    :returns: Inserted post documents (list of dicts).
    """
    posts = []

    for i in range(consts.NB_POSTS):
        user = random.choice(users)

        posts.append({
            "userId": user["_id"],
            "content": fake.sentence(),
            "created_at": resolve_created_at(created_at)
        })

    result = db["Posts"].insert_many(posts)

    # Add the generated IDs to the objects
    for doc, id in zip(posts, result.inserted_ids):
        doc["_id"] = id

    for post in posts:
        # Distribute posts between groups and pages.
        if random.random() < 0.5:
            group = random.choice(groups)
            db["Groups"].update_one(
                {"_id": group["_id"]},
                {"$addToSet": {"posts": post["_id"]}}
            )
        else:
            page = random.choice(pages)
            db["Pages"].update_one(
                {"_id": page["_id"]},
                {"$addToSet": {"posts": post["_id"]}}
            )

    return posts


def generate_comments(posts, created_at: datetime | str | None = None) -> None:
    """
    Create and insert randomized comments linked to existing posts.
    :param posts: Available posts to link comments to (list of dicts).
    """
    comments = []

    for i in range(consts.NB_COMMENTS):
        post = random.choice(posts)

        comments.append({
            "postId": post["_id"],
            "content": fake.sentence(),
            "created_at": resolve_created_at(created_at)
        })

    db["Comments"].insert_many(comments)


def main() -> None:
    """
    Run the full database reset and sample data generation pipeline.
    """
    # print("Reset DB...")
    # reset_db()

    print("Generating groups...")
    groups = generate_groups()

    print("Generating pages...")
    pages = generate_pages()

    print("Generating users...")
    users = generate_users(groups, pages)

    print("Generating posts...")
    posts = generate_posts(users, groups, pages)

    print("Generating comments...")
    generate_comments(posts)

    print("Data generation complete")


if __name__ == "__main__":
    main()
