"""
Utility functions for managing the Neo4j graph database, including user management, relationship management, and page/group management.

This module provides functions to create and delete users, manage friendships, follow pages, and handle group memberships.
It serves as the core interface for interacting with the Neo4j database in the context of the social media application.
"""

from src import user_consts as consts
from py2neo import Graph

graph = Graph(consts.NEO4J_URI, auth=(consts.NEO4J_USER, consts.NEO4J_PASSWORD))



def test_neo4j_connection() -> bool:
    """
    Test if Neo4j connection is working.
    :return: True if connection successful, raises exception otherwise.
    """
    try:
        result = graph.run("RETURN 1 as test").to_table()
        return True
    except Exception as e:
        raise ConnectionError(f"Failed to connect to Neo4j: {e}")


def reset_db() -> None:
    """
    Remove all nodes and relationships from the graph.
    """
    graph.run("MATCH (n) DETACH DELETE n")


# --- USER MANAGEMENT ---

def update_user(user_id: str, username: str = None, role: str = None, profile_picture: bytes = None) -> None:
    """
    Create or update a user in the graph. Uses MERGE to create if doesn't exist, update if does.
    :param user_id: The identifier of the user (string).
    :param username: The username of the user (string, optional).
    :param role: The role of the user, by default "USER" (string, optional).
    :param profile_picture: The profile picture of the user (binary data, optional).
    """
    updates = {}
    if username is not None:
        updates["username"] = username
    if role is not None:
        updates["role"] = role
    if profile_picture is not None:
        updates["profile_picture"] = profile_picture

    if not updates:
        # Just ensure the node exists
        graph.run("MERGE (u:User {id: $id})", id=user_id)
    else:
        set_clauses = ", ".join([f"u.{key} = ${key}" for key in updates.keys()])
        query = f"MERGE (u:User {{id: $id}}) SET {set_clauses}"
        params = {"id": user_id, **updates}
        graph.run(query, **params)


def delete_user(user_id: str) -> None:
    """
    Delete a user and all their relationships from the graph.
    :param user_id: The identifier of the user to delete (string).
    """
    query = "MATCH (u:User {id: $id}) DETACH DELETE u"
    graph.run(query, id=user_id)


# --- RELATIONSHIP MANAGEMENT ---

def add_friend_link(user_id: str, friend_id: str) -> None:
    """
    Create a bidirectional FRIEND relationship between two users.
    :param user_id: The identifier of the first user (string).
    :param friend_id: The identifier of the second user (string).
    """
    query = """
    MERGE (u1:User {id: $id1})
    MERGE (u2:User {id: $id2})
    MERGE (u1)-[:FRIEND]->(u2)
    MERGE (u2)-[:FRIEND]->(u1)
    """
    graph.run(query, id1=user_id, id2=friend_id)


def remove_friend_link(user_id: str, friend_id: str) -> None:
    """
    Delete the FRIEND relationship between two users.
    :param user_id: The identifier of the first user (string).
    :param friend_id: The identifier of the second user (string).
    """
    query = """
    MATCH (u1:User {id: $id1})-[r:FRIEND]-(u2:User {id: $id2})
    DELETE r
    """
    graph.run(query, id1=user_id, id2=friend_id)


def add_ban_link(user_id: str, banned_id: str) -> None:
    """
    Add a BANNED relationship.
    :param user_id: The identifier of the user who is banning (string).
    :param banned_id: The identifier of the user being banned (string).
    """
    query = """
    MERGE (u:User {id: $uid})
    MERGE (b:User {id: $bid})
    MERGE (u)-[:BANNED]->(b)
    """
    graph.run(query, uid=user_id, bid=banned_id)


def remove_ban_link(user_id: str, banned_id: str) -> None:
    """
    Remove a BANNED relationship.
    :param user_id: The identifier of the user who is unbanning (string).
    :param banned_id: The identifier of the user being unbanned (string).
    """
    query = """
    MATCH (u:User {id: $uid})-[r:BANNED]->(b:User {id: $bid})
    DELETE r
    """
    graph.run(query, uid=user_id, bid=banned_id)


# --- PAGE MANAGEMENT ---

def update_page(page_id: str, name: str = None, **kwargs) -> None:
    """
    Create or update a page in the graph. Uses MERGE to create if doesn't exist, update if does.
    :param page_id: The identifier of the page to update (string).
    :param name: The name of the page (string, optional).
    :param kwargs: Additional fields to update (dict).
    """
    updates = {"name": name} if name else {}
    updates.update(kwargs)

    if not updates:
        graph.run("MERGE (p:Page {id: $id})", id=page_id)
    else:
        set_clauses = ", ".join([f"p.{key} = ${key}" for key in updates.keys()])
        query = f"MERGE (p:Page {{id: $id}}) SET {set_clauses}"
        params = {"id": page_id, **updates}
        graph.run(query, **params)


def add_page_follower_link(user_id: str, page_id: str) -> None:
    """
    Create a FOLLOWS relationship between a user and a page.
    :param user_id: The identifier of the user (string).
    :param page_id: The identifier of the page (string).
    """
    query = """
    MERGE (u:User {id: $uid})
    MERGE (p:Page {id: $pid})
    MERGE (u)-[:FOLLOWS]->(p)
    """
    graph.run(query, uid=user_id, pid=page_id)


def remove_page_follower_link(user_id: str, page_id: str) -> None:
    """
    Delete a FOLLOWS relationship between a user and a page.
    :param user_id: The identifier of the user (string).
    :param page_id: The identifier of the page (string).
    """
    query = """
    MATCH (u:User {id: $uid})-[r:FOLLOWS]->(p:Page {id: $pid})
    DELETE r
    """
    graph.run(query, uid=user_id, pid=page_id)


def delete_page(page_id: str) -> None:
    """
    Delete a page and all its relationships from the graph.
    :param page_id: The identifier of the page to delete (string).
    """
    query = "MATCH (p:Page {id: $id}) DETACH DELETE p"
    graph.run(query, id=page_id)


# --- GROUP MANAGEMENT ---

def update_group(group_id: str, name: str = None, **kwargs) -> None:
    """
    Create or update a group in the graph. Uses MERGE to create if doesn't exist, update if does.
    :param group_id: The identifier of the group to update (string).
    :param name: The name of the group (string, optional).
    :param kwargs: Additional fields to update (dict).
    """
    updates = {"name": name} if name else {}
    updates.update(kwargs)

    if not updates:
        graph.run("MERGE (g:Group {id: $id})", id=group_id)
    else:
        set_clauses = ", ".join([f"g.{key} = ${key}" for key in updates.keys()])
        query = f"MERGE (g:Group {{id: $id}}) SET {set_clauses}"
        params = {"id": group_id, **updates}
        graph.run(query, **params)


def add_group_member_link(user_id: str, group_id: str) -> None:
    """
    Create a MEMBER relationship between a user and a group.
    :param user_id: The identifier of the user (string).
    :param group_id: The identifier of the group (string).
    """
    query = """
    MERGE (u:User {id: $uid})
    MERGE (g:Group {id: $gid})
    MERGE (u)-[:MEMBER]->(g)
    """
    graph.run(query, uid=user_id, gid=group_id)


def remove_group_member_link(user_id: str, group_id: str) -> None:
    """
    Delete a MEMBER relationship between a user and a group.
    :param user_id: The identifier of the user (string).
    :param group_id: The identifier of the group (string).
    """
    query = """
    MATCH (u:User {id: $uid})-[r:MEMBER]->(g:Group {id: $gid})
    DELETE r
    """
    graph.run(query, uid=user_id, gid=group_id)


def delete_group(group_id: str) -> None:
    """
    Delete a group and all its relationships from the graph.
    :param group_id: The identifier of the group to delete (string).
    """
    query = "MATCH (g:Group {id: $id}) DETACH DELETE g"
    graph.run(query, id=group_id)
