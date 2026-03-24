"""
This module initializes the Neo4j database with randomized data for users, groups, and pages.

This includes functions to reset the database, generate groups and pages, create users, and link them to friends, groups, and pages.
The main function orchestrates the entire seeding process.
"""

from src import user_consts as consts
from src.neo4j.utils import (
    create_user, add_friend_link, add_group_link, follow_page_link, create_group, create_page, reset_db
)

from py2neo import Graph
from faker import Faker
import random

fake = Faker()

graph = Graph(consts.NEO4J_URI, auth=(consts.NEO4J_USER, consts.NEO4J_PASSWORD))



def generate_groups() -> list[str]:
    """
    Create and insert randomized groups with associated tags.
    :return: List of group identifiers created (list of strings).
    """
    groups = []
    for i in range(consts.NB_GROUPS):
        group_id = f"g{i}"
        tags = [fake.word() for _ in range(2)]
        create_group(group_id, fake.word(), tags=tags)
        groups.append(group_id)
    return groups


def generate_pages() -> list[str]:
    """
    Create and insert randomized pages with associated tags.
    :return: List of page identifiers created (list of strings).
    """
    pages = []
    for i in range(consts.NB_PAGES):
        page_id = f"p{i}"
        tags = [fake.word() for _ in range(2)]
        create_page(page_id, fake.word(), tags=tags)
        pages.append(page_id)
    return pages


def generate_users(groups: list[int], pages: list[int]):
    """
    Create and insert randomized users, and link them to random friends, groups, and pages.
    :param groups: List of group IDs to link users to (list of integers).
    :param pages: List of page IDs to link users to (list of integers).
    """
    users = []

    for i in range(consts.NB_USERS):
        create_user(
            user_id=str(i),
            username=fake.user_name(),
            role="ADMIN" if random.random() < 0.2 else "USER",
            profile_picture=None
        )
        users.append(i)

    for user in users:
        # FRIENDS
        friends = random.sample(users, k=random.randint(1, 3))
        for f in friends:
            if f != user:
                add_friend_link(str(user), str(f))

        # GROUPS
        for g in random.sample(groups, k=random.randint(1, 2)):
            add_group_link(str(user), str(g))

        # PAGES
        for p in random.sample(pages, k=random.randint(1, 2)):
            follow_page_link(str(user), str(p))


def seed_faker() -> None:
    groups = generate_groups()
    pages = generate_pages()
    generate_users(groups, pages)


def main() -> None:
    print("Reset DB...")
    reset_db()
    print("Seeding faker data...")
    seed_faker()
    print("Done")


if __name__ == "__main__":
    main()
