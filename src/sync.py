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

from bson import ObjectId
import threading


def _to_string(obj_id) -> str:
    """
    Convert ObjectId to string representation.
    :param obj_id: The ObjectId or string to convert.
    :return: String representation of the ID.
    """
    if isinstance(obj_id, ObjectId):
        return str(obj_id)
    return str(obj_id) if obj_id else ""


def _convert_list_to_strings(obj_list) -> set:
    """
    Convert a list of ObjectIds/values to a set of strings.
    :param obj_list: List of ObjectIds or strings.
    :return: Set of string representations.
    """
    return set(_to_string(item) for item in obj_list)


def sync_users(change) -> None:
    """
    Synchronize user changes from MongoDB to Neo4j. This function handles insertions, updates, and deletions of user documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = _to_string(change["documentKey"]["_id"])

    if op == "insert":
        # Create user with username on insert
        update_user(user_id=doc_id, username=doc.get("username", ""))

        # Sync initial friends
        friends = doc.get("friends", [])
        for friend_id in friends:
            add_friend_link(doc_id, _to_string(friend_id))

        # Sync initial banned users
        banned = doc.get("usersBanned", [])
        for banned_id in banned:
            add_ban_link(doc_id, _to_string(banned_id))

        # Sync initial groups
        groups = doc.get("groups", [])
        for group_id in groups:
            add_group_member_link(doc_id, _to_string(group_id))

        # Sync initial pages
        pages = doc.get("pages", [])
        for page_id in pages:
            add_page_follower_link(doc_id, _to_string(page_id))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]

        # Handle user field updates (username, email, role, etc.)
        user_update_fields = {}
        if "username" in updated:
            user_update_fields["username"] = updated["username"]
        if "email" in updated:
            user_update_fields["email"] = updated["email"]
        if "role" in updated:
            user_update_fields["role"] = updated["role"]
        if "profilePicture" in updated:
            user_update_fields["profile_picture"] = updated["profilePicture"]

        if user_update_fields:
            update_user(user_id=doc_id, **user_update_fields)

        # Handle friends array changes
        if "friends" in updated:
            old_doc = db["Users"].find_one({"_id": ObjectId(doc_id) if isinstance(doc_id, str) else doc_id})
            old_friends = _convert_list_to_strings(old_doc.get("friends", []) if old_doc else [])
            new_friends = _convert_list_to_strings(updated.get("friends", []))

            # Friends added
            for friend_id in new_friends - old_friends:
                try:
                    add_friend_link(doc_id, friend_id)
                except Exception as e:
                    print(f"[Friends Add] Error linking {doc_id} -> {friend_id}: {e}")

            # Friends removed
            for friend_id in old_friends - new_friends:
                try:
                    remove_friend_link(doc_id, friend_id)
                except Exception as e:
                    print(f"[Friends Remove] Error unlinking {doc_id} -> {friend_id}: {e}")

        # Handle banned users changes
        if "usersBanned" in updated:
            old_doc = db["Users"].find_one({"_id": ObjectId(doc_id) if isinstance(doc_id, str) else doc_id})
            old_banned = _convert_list_to_strings(old_doc.get("usersBanned", []) if old_doc else [])
            new_banned = _convert_list_to_strings(updated.get("usersBanned", []))

            # Users banned
            for banned_id in new_banned - old_banned:
                try:
                    add_ban_link(doc_id, banned_id)
                except Exception as e:
                    print(f"[Ban Add] Error banning {banned_id} by {doc_id}: {e}")

            # Users unbanned
            for banned_id in old_banned - new_banned:
                try:
                    remove_ban_link(doc_id, banned_id)
                except Exception as e:
                    print(f"[Ban Remove] Error unbanning {banned_id} by {doc_id}: {e}")

        # Handle groups array changes
        if "groups" in updated:
            old_doc = db["Users"].find_one({"_id": ObjectId(doc_id) if isinstance(doc_id, str) else doc_id})
            old_groups = _convert_list_to_strings(old_doc.get("groups", []) if old_doc else [])
            new_groups = _convert_list_to_strings(updated.get("groups", []))

            # Groups joined
            for group_id in new_groups - old_groups:
                try:
                    add_group_member_link(doc_id, group_id)
                except Exception as e:
                    print(f"[Group Join] Error adding {doc_id} to group {group_id}: {e}")

            # Groups left
            for group_id in old_groups - new_groups:
                try:
                    remove_group_member_link(doc_id, group_id)
                except Exception as e:
                    print(f"[Group Leave] Error removing {doc_id} from group {group_id}: {e}")

        # Handle pages array changes
        if "pages" in updated:
            old_doc = db["Users"].find_one({"_id": ObjectId(doc_id) if isinstance(doc_id, str) else doc_id})
            old_pages = _convert_list_to_strings(old_doc.get("pages", []) if old_doc else [])
            new_pages = _convert_list_to_strings(updated.get("pages", []))

            # Pages followed
            for page_id in new_pages - old_pages:
                try:
                    add_page_follower_link(doc_id, page_id)
                except Exception as e:
                    print(f"[Page Follow] Error following page {page_id} by {doc_id}: {e}")

            # Pages unfollowed
            for page_id in old_pages - new_pages:
                try:
                    remove_page_follower_link(doc_id, page_id)
                except Exception as e:
                    print(f"[Page Unfollow] Error unfollowing page {page_id} by {doc_id}: {e}")

    elif op == "delete":
        delete_user(doc_id)


def sync_groups(change) -> None:
    """
    Synchronize group changes from MongoDB to Neo4j. This function handles insertions, updates, and deletions of group documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = _to_string(change["documentKey"]["_id"])

    if op == "insert":
        update_group(group_id=doc_id, name=doc.get("name", ""))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]
        # Only update name and tags, skip posts array
        group_update_fields = {}
        if "name" in updated:
            group_update_fields["name"] = updated["name"]
        if "tags" in updated:
            group_update_fields["tags"] = updated["tags"]

        if group_update_fields:
            update_group(group_id=doc_id, **group_update_fields)

    elif op == "delete":
        delete_group(doc_id)


def sync_pages(change) -> None:
    """
    Synchronize page changes from MongoDB to Neo4j. This function handles insertions, updates, and deletions of page documents.
    :param change: The change event from MongoDB, containing details about the operation type, the document affected, and the updated fields.
    """
    op = change["operationType"]
    doc = change.get("fullDocument", {})
    doc_id = _to_string(change["documentKey"]["_id"])

    if op == "insert":
        update_page(page_id=doc_id, name=doc.get("name", ""))

    elif op == "update":
        updated = change["updateDescription"]["updatedFields"]
        # Only update name and tags, skip posts array
        page_update_fields = {}
        if "name" in updated:
            page_update_fields["name"] = updated["name"]
        if "tags" in updated:
            page_update_fields["tags"] = updated["tags"]

        if page_update_fields:
            update_page(page_id=doc_id, **page_update_fields)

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
            print(f"[{collection_name}] Error: {e}")

def main() -> None:
    """
    Main function to start watching MongoDB collections and synchronizing changes to Neo4j.
    """
    threads = [
        threading.Thread(target=watch, args=("Users", sync_users)),
        threading.Thread(target=watch, args=("Groups", sync_groups)),
        threading.Thread(target=watch, args=("Pages", sync_pages)),
    ]

    for t in threads:
        t.start()

    for t in threads:
        t.join()
