"""
This module synchronizes MongoDB collections with Neo4j.
It watches for changes in the "Users", "Groups", and "Pages" collections and updates the corresponding nodes in Neo4j accordingly.
Each collection is handled in a separate thread to ensure real-time synchronization without blocking the main application.
"""

from src.mongo.init import db
from src.neo4j.utils import (
    update_user, delete_user,
    add_friend_link, remove_friend_link,
    add_ban_link, remove_ban_link,
    update_group, delete_group,
    add_group_member_link, remove_group_member_link,
    update_page, delete_page,
    add_page_follower_link, remove_page_follower_link
)

import threading


def sync_users(change) -> None:
    """
    Synchronize user changes from MongoDB to Neo4j. This function handles insertions, updates, and deletions of user documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        # Create user with username on insert
        update_user(user_id=doc_id, username=doc.get("username", ""))
        # Sync initial friends
        friends = doc.get("friends", [])
        for friend_id in friends:
            add_friend_link(doc_id, str(friend_id))
        # Sync initial banned users
        banned = doc.get("usersBanned", [])
        for banned_id in banned:
            add_ban_link(doc_id, str(banned_id))
        # Sync initial groups
        groups = doc.get("groups", [])
        for group_id in groups:
            add_group_member_link(doc_id, str(group_id))
        # Sync initial pages
        pages = doc.get("pages", [])
        for page_id in pages:
            add_page_follower_link(doc_id, str(page_id))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]

        # Handle user field updates (username, email, etc.)
        user_fields = {k: v for k, v in updated.items()
                      if k not in ["friends", "groups", "pages", "usersBanned"]}
        if user_fields:
            update_user(user_id=doc_id, **user_fields)

        # Handle friends array changes
        if "friends" in updated:
            old_doc = db["Users"].find_one({"_id": doc_id})
            old_friends = set(old_doc.get("friends", []) if old_doc else [])
            new_friends = set(updated.get("friends", []))

            # Friends added
            for friend_id in new_friends - old_friends:
                add_friend_link(doc_id, str(friend_id))

            # Friends removed
            for friend_id in old_friends - new_friends:
                remove_friend_link(doc_id, str(friend_id))

        # Handle banned users changes
        if "usersBanned" in updated:
            old_doc = db["Users"].find_one({"_id": doc_id})
            old_banned = set(old_doc.get("usersBanned", []) if old_doc else [])
            new_banned = set(updated.get("usersBanned", []))

            # Users banned
            for banned_id in new_banned - old_banned:
                add_ban_link(doc_id, str(banned_id))

            # Users unbanned
            for banned_id in old_banned - new_banned:
                remove_ban_link(doc_id, str(banned_id))

        # Handle groups array changes
        if "groups" in updated:
            old_doc = db["Users"].find_one({"_id": doc_id})
            old_groups = set(old_doc.get("groups", []) if old_doc else [])
            new_groups = set(updated.get("groups", []))

            # Groups joined
            for group_id in new_groups - old_groups:
                add_group_member_link(doc_id, str(group_id))

            # Groups left
            for group_id in old_groups - new_groups:
                remove_group_member_link(doc_id, str(group_id))

        # Handle pages array changes
        if "pages" in updated:
            old_doc = db["Users"].find_one({"_id": doc_id})
            old_pages = set(old_doc.get("pages", []) if old_doc else [])
            new_pages = set(updated.get("pages", []))

            # Pages followed
            for page_id in new_pages - old_pages:
                add_page_follower_link(doc_id, str(page_id))

            # Pages unfollowed
            for page_id in old_pages - new_pages:
                remove_page_follower_link(doc_id, str(page_id))

        update_user(user_id=doc_id, **updated)

    elif op == "delete":
        delete_user(doc_id)


def sync_groups(change) -> None:
    """
    Synchronize group changes from MongoDB to Neo4j. This function handles insertions and deletions of group documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        update_group(group_id=doc_id, name=doc.get("name", ""))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]
        if updated:
            update_group(group_id=doc_id, updates=updated)

    elif op == "delete":
        delete_group(doc_id)


def sync_pages(change) -> None:
    """
    Synchronize page changes from MongoDB to Neo4j. This function handles insertions and deletions of page documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = str(change["documentKey"]["_id"])

    if op == "insert":
        update_page(page_id=doc_id, name=doc.get("name", ""))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]
        if updated:
            update_page(page_id=doc_id, updates=updated)

    elif op == "delete":
        delete_page(doc_id)


def watch(collection_name, handler) -> None:
    """
    Watch a MongoDB collection for changes and call the handler function for each change.
    :param collection_name: The name of the MongoDB collection to watch (string).
    :param handler: The function to call for each change event, which takes the change document as an argument (function).
    """
    print(f"Watching {collection_name}...")
    for change in db[collection_name].watch(full_document="updateLookup"):
        try:
            handler(change)
            print(f"[{collection_name}] {change['operationType']} OK")
        except Exception as e:
            print(f"Erreur : {e}")


threads = [
    threading.Thread(target=watch, args=("Users", sync_users)),
    threading.Thread(target=watch, args=("Groups", sync_groups)),
    threading.Thread(target=watch, args=("Pages", sync_pages)),
]

for t in threads:
    t.start()

for t in threads:
    t.join()
