from src.neo4j.init import graph
from src.neo4j.utils import (
    sync_user, delete_user_node, add_friend_link,
    remove_friend_link, add_ban_link
)

def reset_test_graph():
    """
    Clean up graph data by removing nodes with IDs starting with 'test_'.
    """
    query = "MATCH (n) WHERE n.id STARTS WITH 'test_' DETACH DELETE n"
    graph.run(query)

def test_neo4j_operations():
    """
    Test all graph-related operations for Day 1 requirements.
    """
    print("=== TESTING NEO4J OPERATIONS ===")
    reset_test_graph()

    # Test: Create Users
    sync_user("test_u1", "alice")
    sync_user("test_u2", "bob")
    user = graph.evaluate("MATCH (u:User {id: 'test_u1'}) RETURN u")
    assert user is not None and user["username"] == "alice"

    # Test: Friendships (Bidirectional)
    add_friend_link("test_u1", "test_u2")
    count = graph.evaluate("""
        MATCH (u1:User {id: 'test_u1'})-[r:FRIEND]-(u2:User {id: 'test_u2'}) 
        RETURN count(r)
    """)
    assert count >= 2

    # Test: Bans
    add_ban_link("test_u1", "test_u2")

    # On ajoute RETURN devant EXISTS
    is_banned = graph.evaluate("""
            RETURN EXISTS((:User {id: 'test_u1'})-[:BANNED]->(:User {id: 'test_u2'}))
        """)
    assert is_banned is True

    # Test: Delete Node
    delete_user_node("test_u1")
    user = graph.evaluate("MATCH (u:User {id: 'test_u1'}) RETURN u")
    assert user is None

    print("✅ test_neo4j_operations OK")

if __name__ == "__main__":
    test_neo4j_operations()