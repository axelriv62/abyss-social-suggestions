"""
Generate and seed sample MongoDB data for the social-style collections.

This script resets the target collections and generates randomized users,
groups, pages, posts, and comments for local development/testing.
"""

import random
from faker import Faker
from pymongo import MongoClient
from src import user_consts as consts

# Create a separate client for data operations to avoid circular imports
client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]

fake = Faker()

# Dataset sizes used by the generators below.
NUM_USERS = 30
NUM_GROUPS = 8
NUM_PAGES = 8
NUM_POSTS = 50
NUM_COMMENTS = 50


def reset_db():
    """Remove all documents from Users, Groups, Pages, Posts, and Comments."""
    db["Users"].delete_many({})
    db["Groups"].delete_many({})
    db["Pages"].delete_many({})
    db["Posts"].delete_many({})
    db["Comments"].delete_many({})


def generate_groups():
    """
    Create and insert randomized groups.

    Returns:
        list[dict]: Inserted group documents.
    """
    groups = []
    for i in range(NUM_GROUPS):
        groups.append({
            "_id": f"g{i}",
            "name": fake.word(),
            "tags": [fake.word(), fake.word()],
            "posts": []
        })
    db["Groups"].insert_many(groups)
    return groups


def generate_pages():
    """
    Create and insert randomized pages.

    Returns:
        list[dict]: Inserted page documents.
    """
    pages = []
    for i in range(NUM_PAGES):
        pages.append({
            "_id": f"p{i}",
            "name": fake.word(),
            "tags": [fake.word(), fake.word()],
            "posts": []
        })
    db["Pages"].insert_many(pages)
    return pages


def generate_users(groups, pages):
    """
    Create and insert randomized users with memberships and friend links.

    Args:
        groups (list[dict]): Available groups.
        pages (list[dict]): Available pages.

    Returns:
        list[dict]: Inserted user documents.
    """
    users = []

    for i in range(NUM_USERS):
        user_id = f"u{i}"

        user_groups = random.sample(
            [g["_id"] for g in groups],
            k=random.randint(1, 3)
        )

        user_pages = random.sample(
            [p["_id"] for p in pages],
            k=random.randint(1, 3)
        )

        users.append({
            "_id": user_id,
            "username": fake.user_name(),
            "email": fake.email(),
            "friends": [],
            "groups": user_groups,
            "pages": user_pages
        })

    db["Users"].insert_many(users)

    for user in users:
        # Build a friend list excluding the current user.
        possible_friends = [u["_id"] for u in users if u["_id"] != user["_id"]]

        friends = random.sample(
            possible_friends,
            k=random.randint(2, 5)
        )

        db["Users"].update_one(
            {"_id": user["_id"]},
            {"$set": {"friends": friends}}
        )

    return users


def generate_posts(users, groups, pages):
    """
    Create and insert randomized posts, then attach each post to a group or page.

    Args:
        users (list[dict]): Available users.
        groups (list[dict]): Available groups.
        pages (list[dict]): Available pages.

    Returns:
        list[dict]: Inserted post documents.
    """
    posts = []

    for i in range(NUM_POSTS):
        user = random.choice(users)
        post_id = f"post{i}"

        posts.append({
            "_id": post_id,
            "userId": user["_id"],
            "content": fake.sentence()
        })

    db["Posts"].insert_many(posts)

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


def generate_comments(posts):
    """
    Create and insert randomized comments linked to existing posts.

    Args:
        posts (list[dict]): Available posts.

    Returns:
        None
    """
    comments = []

    for i in range(NUM_COMMENTS):
        post = random.choice(posts)

        comments.append({
            "_id": f"c{i}",
            "postId": post["_id"],
            "content": fake.sentence()
        })

    db["Comments"].insert_many(comments)


def main():
    """Run the full database reset and sample data generation pipeline."""
    print("Reset DB...")
    reset_db()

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