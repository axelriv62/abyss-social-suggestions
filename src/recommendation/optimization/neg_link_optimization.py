"""
Test script for evaluating and optimizing Negative Link recommendation algorithm weights.
Uses the JaccardWeightOptimizer to find optimal weights.
"""

from typing import Dict

import src.user_consts as consts
from hyperparam_optimizer import JaccardWeightOptimizer, replace_weights_config_if_needed
from one_hop_optimization import run_diagnostics, get_test_users_from_db


def get_test_data_neglink(user_id: str) -> Dict:
    """Get expected recommendations for Negative Link algorithm validation."""
    query = """
    MATCH (u:User {id: $user_id})

    // Get user's actual connections
    OPTIONAL MATCH (u)-[:FRIEND]-(f:User)
    WITH u, collect(DISTINCT f.id) AS friends

    OPTIONAL MATCH (u)-[:MEMBER]->(g:Group)
    WITH u, friends, collect(DISTINCT g.id) AS groups

    OPTIONAL MATCH (u)-[:FOLLOWS]->(p:Page)
    WITH u, friends, groups, collect(DISTINCT p.id) AS pages

    // Get users with mutual connections (but not direct friends)
    OPTIONAL MATCH (u)-[:FRIEND]-(f1:User)-[:FRIEND]-(mutual:User)
    WHERE mutual.id <> u.id AND NOT (u)-[:FRIEND]-(mutual)
    WITH u, friends, groups, pages, collect(DISTINCT mutual.id) AS mutual_friend_users

    // Groups with mutual members (friends are members)
    OPTIONAL MATCH (u)-[:FRIEND]-(f2:User)-[:MEMBER]->(rec_group:Group)
    WHERE NOT rec_group.id IN groups
    WITH u, friends, groups, pages, mutual_friend_users, collect(DISTINCT rec_group.id) AS shared_groups

    // Pages with mutual followers (friends follow)
    OPTIONAL MATCH (u)-[:FRIEND]-(f3:User)-[:FOLLOWS]->(rec_page:Page)
    WHERE NOT rec_page.id IN pages

    RETURN 
        mutual_friend_users,
        shared_groups,
        collect(DISTINCT rec_page.id) AS shared_pages
    """

    try:
        result = consts.graph.run(query, user_id=user_id).data()
        if not result or not result[0]:
            return {"users": [], "groups": [], "pages": []}

        data = result[0]
        return {
            "users": data.get('mutual_friend_users', []) or [],
            "groups": data.get('shared_groups', []) or [],
            "pages": data.get('shared_pages', []) or []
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
    print("=== Expected Negative Link Recommendations ===")
    for user_id in test_user_ids:
        test_data = get_test_data_neglink(user_id)
        print(f"\nUser {user_id}:")
        print(f"  - Users via mutual connections: {len(test_data.get('users', []))} items")
        print(f"  - Groups via friends: {len(test_data.get('groups', []))} items")
        print(f"  - Pages via friends: {len(test_data.get('pages', []))} items")

    # Create optimizer for Negative Link algorithm
    print("\n=== Running Negative Link Weight Optimization ===\n")
    optimizer = JaccardWeightOptimizer(algorithm="neg-link", weight_range=(0.0, 1.0), num_steps=10)
    results = optimizer.optimize(
        test_data_func=get_test_data_neglink,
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
        algorithm="neg_link",
        weights=results['best_weights'],
        score=results['best_score']
    )

    print("\n✓ Negative Link Optimization complete!")
