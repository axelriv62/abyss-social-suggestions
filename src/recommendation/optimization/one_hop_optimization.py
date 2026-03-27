"""
Test script for evaluating and optimizing Jaccard similarity weights.
Uses Neo4j data to test recommendation algorithms.
"""

from typing import List, Dict

from hyperparam_optimizer import JaccardWeightOptimizer, replace_weights_config_if_needed
import src.user_consts as consts

graph = consts.graph


# ============ DIAGNOSTIC ============
def run_diagnostics():
    """Run Neo4j diagnostics to verify data integrity."""
    print("\n" + "=" * 60)
    print("DIAGNOSTIC: Checking Neo4j Data and Relationships")
    print("=" * 60)

    # Count nodes
    user_count = graph.run("MATCH (u:User) RETURN count(u) AS count").data()[0]['count']
    group_count = graph.run("MATCH (g:Group) RETURN count(g) AS count").data()[0]['count']
    page_count = graph.run("MATCH (p:Page) RETURN count(p) AS count").data()[0]['count']

    print(f"\nNodes in Neo4j:")
    print(f"  - Users: {user_count}")
    print(f"  - Groups: {group_count}")
    print(f"  - Pages: {page_count}")

    # Count relationships
    friend_rel = graph.run("MATCH ()-[r:FRIEND]-() RETURN count(r) AS count").data()[0]['count']
    member_rel = graph.run("MATCH ()-[r:MEMBER]-() RETURN count(r) AS count").data()[0]['count']
    follows_rel = graph.run("MATCH ()-[r:FOLLOWS]-() RETURN count(r) AS count").data()[0]['count']
    banned_rel = graph.run("MATCH ()-[r:BANNED]-() RETURN count(r) AS count").data()[0]['count']

    print(f"\nRelationships in Neo4j:")
    print(f"  - FRIEND: {friend_rel}")
    print(f"  - MEMBER: {member_rel}")
    print(f"  - FOLLOWS: {follows_rel}")
    print(f"  - BANNED: {banned_rel}")

    # Sample one user with full details
    sample_query = """
    MATCH (u:User)
    OPTIONAL MATCH (u)-[:FRIEND]-(f:User)
    OPTIONAL MATCH (u)-[:MEMBER]->(g:Group)
    OPTIONAL MATCH (u)-[:FOLLOWS]->(p:Page)
    RETURN 
        u.id AS user_id,
        u.username AS username,
        count(DISTINCT f) AS friend_count,
        count(DISTINCT g) AS group_count,
        count(DISTINCT p) AS page_count
    LIMIT 1
    """

    sample = graph.run(sample_query).data()
    if sample:
        s = sample[0]
        print(f"\nSample User: {s['user_id']} (@{s['username']})")
        print(f"  - Friends: {s['friend_count']}")
        print(f"  - Groups: {s['group_count']}")
        print(f"  - Pages: {s['page_count']}")
    else:
        print("\n⚠️  No users found in Neo4j!")

    # Test if user matching works
    test_id_query = """
    MATCH (u:User)
    RETURN u.id AS id, u.username AS username
    LIMIT 3
    """

    test_users = graph.run(test_id_query).data()
    print(f"\nFirst 3 users in Neo4j:")
    for u in test_users:
        print(f"  - ID: {u['id']} | Username: {u['username']}")

    print("\n" + "=" * 60 + "\n")


# ============ TEST DATA FUNCTIONS ============

def get_test_users_from_db(limit: int = 5) -> List[str]:
    """
    Fetch user IDs from the database for testing.

    :param limit: Number of users to fetch.
    :return: List of Neo4j user IDs.
    """
    query = """
    MATCH (u:User)
    RETURN u.id AS id
    LIMIT $limit
    """
    results = graph.run(query, limit=limit).data()
    return [result['id'] for result in results]


def get_test_data_validation_based(user_id: str) -> Dict:
    """
    PROPER test strategy: Use existing connections to validate recommendations.

    Instead of hiding connections (which fails), we:
    1. Get the user's actual friends, groups, and pages
    2. Use these as "expected" recommendations
    3. Check if the algorithm finds similar items that share these connections
    4. This validates that the algorithm produces REASONABLE recommendations

    The metric is: "If I'm recommended a user/group/page, does it actually
    share groups/pages with me or have overlap with my friends?"

    :param user_id: Neo4j user ID
    :return: Dictionary with current connections to validate against
    """
    query = """
    MATCH (u:User {id: $user_id})
    
    // Get user's actual connections
    OPTIONAL MATCH (u)-[:FRIEND]-(f:User)
    WITH u, collect(DISTINCT f.id) AS friends
    
    OPTIONAL MATCH (u)-[:MEMBER]->(g:Group)
    WITH u, friends, collect(DISTINCT g.id) AS groups
    
    OPTIONAL MATCH (u)-[:FOLLOWS]->(p:Page)
    WITH u, friends, groups, collect(DISTINCT p.id) AS pages
    
    // Get recommendations that should be found
    // Users sharing groups/pages with this user
    UNWIND (groups + pages) AS connection_id
    MATCH (item:Group|Page {id: connection_id})
    OPTIONAL MATCH (other_user:User)-[:MEMBER|FOLLOWS]->(item)
    WHERE other_user.id <> u.id AND NOT (u)-[:FRIEND]-(other_user)
    WITH u, friends, groups, pages, collect(DISTINCT other_user.id) AS similar_users
    
    // Groups that friends are members of (but user is not)
    UNWIND friends AS friend_id
    MATCH (f:User {id: friend_id})
    OPTIONAL MATCH (f)-[:MEMBER]->(rec_group:Group)
    WHERE NOT rec_group.id IN groups
    WITH u, friends, groups, pages, similar_users, collect(DISTINCT rec_group.id) AS friend_groups
    
    // Pages that friends follow (but user doesn't)
    UNWIND friends AS friend_id2
    MATCH (f2:User {id: friend_id2})
    OPTIONAL MATCH (f2)-[:FOLLOWS]->(rec_page:Page)
    WHERE NOT rec_page.id IN pages
    
    RETURN 
        friends, 
        groups, 
        pages,
        similar_users,
        friend_groups,
        collect(DISTINCT rec_page.id) AS friend_pages
    """

    try:
        result = graph.run(query, user_id=user_id).data()
        if not result or not result[0]:
            return {"users": [], "groups": [], "pages": []}

        data = result[0]

        # Return EXPECTED recommendations (what the algorithm SHOULD find)
        return {
            "users": data.get('similar_users', []) or [], # Users sharing groups/pages
            "groups": data.get('friend_groups', []) or [], # Groups friends are in
            "pages": data.get('friend_pages', []) or [] # Pages friends follow
        }
    except Exception as e:
        print(f"Error getting test data for user {user_id}: {e}")
        return {"users": [], "groups": [], "pages": []}


if __name__ == "__main__":
    # Run diagnostics
    run_diagnostics()

    # Fetch test users
    test_user_ids = get_test_users_from_db(limit=5)
    print(f"Test user IDs: {test_user_ids}\n")

    # Debug: Check what recommendations SHOULD be found
    print("=== Expected Recommendations (What Algorithm Should Find) ===")
    for user_id in test_user_ids:
        test_data = get_test_data_validation_based(user_id)
        print(f"\nUser {user_id}:")
        print(f"  - Users sharing groups/pages (should recommend): {len(test_data.get('users', []))} items")
        print(f"  - Groups friends are in (should recommend): {len(test_data.get('groups', []))} items")
        print(f"  - Pages friends follow (should recommend): {len(test_data.get('pages', []))} items")

    # Create optimizer and run optimization
    print("\n=== Running Optimization ===\n")
    optimizer = JaccardWeightOptimizer(algorithm="1hop", weight_range=(0.0, 1.0), num_steps=10)
    results = optimizer.optimize(
        test_data_func=get_test_data_validation_based,
        user_ids=test_user_ids,
        top_k=10
    )

    print(f"Best Weights: {results['best_weights']}")
    print(f"Best Score: {results['best_score']:.4f}\n")

    # Show top 5 weight combinations
    print("=== Top 5 Weight Combinations ===")
    sorted_history = sorted(results['history'], key=lambda x: x['avg_score'], reverse=True)[:5]
    for i, entry in enumerate(sorted_history, 1):
        w = entry['weights']
        print(f"{i}. Score: {entry['avg_score']:.4f} | "
              f"Friends: {w['friends_weight']:.3f}, "
              f"Groups: {w['groups_weight']:.3f}, "
              f"Pages: {w['pages_weight']:.3f}")

    # Update best weights in config if needed
    replace_weights_config_if_needed(
        algorithm="one_hop",
        weights=results['best_weights'],
        score=results['best_score']
    )

    print("\n✓ Optimization complete!")
