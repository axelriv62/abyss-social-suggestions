from src.neo4j.init import graph

# --- USER MANAGEMENT ---

def sync_user(user_id: str, username: str, role: str = "USER", profile_picture: bytes = None) -> None:
    """
    Create or update a user in the graph.
    Called when a user is created in MongoDB.
    """
    query = """
    MERGE (u:User {id: $id})
    SET u.username = $username
    SET u.role = $role
    SET u.profilePicture = $profile_picture
    """
    graph.run(query, id=user_id, username=username, role=role, profile_picture=profile_picture)

def delete_user_node(user_id: str) -> None:
    """Delete a user and all their relationships from the graph."""
    query = "MATCH (u:User {id: $id}) DETACH DELETE u"
    graph.run(query, id=user_id)

# --- RELATIONSHIP MANAGEMENT (Recommendation core) ---

def add_friend_link(user_id: str, friend_id: str) -> None:
    """
    Create a bidirectional FRIEND relationship between two users.
    """
    query = """
    MATCH (u1:User {id: $id1}), (u2:User {id: $id2})
    MERGE (u1)-[:FRIEND]->(u2)
    MERGE (u2)-[:FRIEND]->(u1)
    """
    graph.run(query, id1=user_id, id2=friend_id)

def remove_friend_link(user_id: str, friend_id: str) -> None:
    """Delete the FRIEND relationship between two users."""
    query = """
    MATCH (u1:User {id: $id1})-[r:FRIEND]-(u2:User {id: $id2})
    DELETE r
    """
    graph.run(query, id1=user_id, id2=friend_id)

# --- PAGE AND GROUP MANAGEMENT ---

def sync_page(page_id: str, name: str) -> None:
    """Create or update a page in the graph."""
    query = "MERGE (p:Page {id: $id}) SET p.name = $name"
    graph.run(query, id=page_id, name=name)

def follow_page_link(user_id: str, page_id: str) -> None:
    """Create a FOLLOWS relationship between a user and a page."""
    query = """
    MATCH (u:User {id: $uid}), (p:Page {id: $pid})
    MERGE (u)-[:FOLLOWS]->(p)
    """
    graph.run(query, uid=user_id, pid=page_id)

# --- SAE-SPECIFIC: BANS ---

def add_ban_link(user_id: str, banned_id: str) -> None:
    """
    Add a BANNED relationship.
    Useful to exclude these people from recommendations later.
    """
    query = """
    MATCH (u:User {id: $uid}), (b:User {id: $bid})
    MERGE (u)-[:BANNED]->(b)
    """
    graph.run(query, uid=user_id, bid=banned_id)