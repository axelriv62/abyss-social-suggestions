"""
This module handles negative link recommendation scenarios for users, groups, and pages.
It uses weighted scoring based on common friends, shared connections with optional weight support.
Includes enriched data from MongoDB.
"""

from typing import List, Dict
from py2neo import Graph

from .optimization.hyperparam_optimizer import load_best_weights
from src.mongo.utils.users import get_user_by_id
from src.mongo.utils.groups import get_group_by_id
from src.mongo.utils.pages import get_page_by_id


def recommend_users(graph: Graph, user_id: str, top_k: int = 10,
                    weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend new friends based on weighted scoring of common friends, groups, and pages.
    Excludes existing friends and users banned by the current user.
    Includes enriched user information from MongoDB.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight'.
    :return: List of recommended users with their total score and MongoDB info.
    """
    if weights is None:
         weights = load_best_weights('neg_link')

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (others:User)

    // FILTERS: Not myself, not already a friend, and not banned by me
    WHERE me <> others 
      AND NOT (me)-[:FRIEND]-(others)
      AND NOT (me)-[:BANNED]->(others)

    // SCORING CRITERIA
    OPTIONAL MATCH (me)-[:FRIEND]-(common_f)-[:FRIEND]-(others)
    OPTIONAL MATCH (me)-[:MEMBER]->(common_g:Group)<-[:MEMBER]-(others)
    OPTIONAL MATCH (me)-[:FOLLOWS]->(common_p:Page)<-[:FOLLOWS]-(others)

    WITH others, 
         count(DISTINCT common_f) AS shared_friends,
         count(DISTINCT common_g) AS shared_groups,
         count(DISTINCT common_p) AS shared_pages

    // Filter to keep only those with at least one commonality
    WHERE shared_friends > 0 OR shared_groups > 0 OR shared_pages > 0

    // WEIGHTED SCORE
    RETURN others.id AS id, 
           shared_friends,
           shared_groups,
           shared_pages,
           (shared_friends * $friends_weight + shared_groups * $groups_weight + shared_pages * $pages_weight) AS score
    ORDER BY score DESC
    LIMIT $top_k
    """

    rows = graph.run(query,
                     user_id=user_id,
                     top_k=top_k,
                     friends_weight=weights['friends_weight'],
                     groups_weight=weights['groups_weight'],
                     pages_weight=weights['pages_weight']).data()

    # Enrich with MongoDB data
    enriched_results = []
    for row in rows:
        user_data = {
            "id": row["id"],
            "score": row["score"],
            "shared_friends": row.get("shared_friends", 0),
            "shared_groups": row.get("shared_groups", 0),
            "shared_pages": row.get("shared_pages", 0)
        }

        try:
            user_info = get_user_by_id(row["id"])
            if user_info:
                user_data["username"] = user_info.get("username")
                user_data["email"] = user_info.get("email")
                user_data["role"] = user_info.get("role")
                user_data["created_at"] = str(user_info.get("created_at"))
        except Exception as e:
            pass

        enriched_results.append(user_data)

    return enriched_results


def recommend_groups(graph: Graph, user_id: str, top_k: int = 10,
                     weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend groups based on friends' membership.
    Includes enriched group information from MongoDB.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with 'friends_weight', 'groups_weight', 'pages_weight'.
    :return: List of recommended groups with their score and MongoDB info.
    """
    if weights is None:
        weights = load_best_weights('neg_link')

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (target_g:Group)
    WHERE NOT (me)-[:MEMBER]->(target_g)

    // Count friends already in the group
    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)-[:MEMBER]->(target_g)
    WITH target_g, count(DISTINCT f) AS friends_count

    WHERE friends_count > 0

    // WEIGHTED SCORE: Use groups_weight to scale the friend count
    RETURN target_g.id AS id, 
           friends_count,
           (friends_count * $groups_weight) AS score
    ORDER BY score DESC
    LIMIT $top_k
    """

    rows = graph.run(query,
                     user_id=user_id,
                     top_k=top_k,
                     groups_weight=weights['groups_weight']).data()

    # Enrich with MongoDB data
    enriched_results = []
    for row in rows:
        group_data = {
            "id": row["id"],
            "score": row["score"],
            "friends_count": row.get("friends_count", 0)
        }

        try:
            group_info = get_group_by_id(row["id"])
            if group_info:
                group_data["name"] = group_info.get("name")
                group_data["tags"] = group_info.get("tags", [])
                group_data["post_count"] = len(group_info.get("posts", []))
                group_data["created_at"] = str(group_info.get("created_at"))
        except Exception as e:
            pass

        enriched_results.append(group_data)

    return enriched_results


def recommend_pages(graph: Graph, user_id: str, top_k: int = 10,
                    weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend pages based on friends' follows.
    Includes enriched page information from MongoDB.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with 'friends_weight', 'groups_weight', 'pages_weight'.
    :return: List of recommended pages with their score and MongoDB info.
    """
    if weights is None:
        weights = load_best_weights('neg_link')

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (target_p:Page)
    WHERE NOT (me)-[:FOLLOWS]->(target_p)

    // Count friends following the page
    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)-[:FOLLOWS]->(target_p)
    WITH target_p, count(DISTINCT f) AS friends_count

    WHERE friends_count > 0

    // WEIGHTED SCORE: Use pages_weight to scale the friend count
    RETURN target_p.id AS id, 
           friends_count,
           (friends_count * $pages_weight) AS score
    ORDER BY score DESC
    LIMIT $top_k
    """

    rows = graph.run(query,
                     user_id=user_id,
                     top_k=top_k,
                     pages_weight=weights['pages_weight']).data()

    # Enrich with MongoDB data
    enriched_results = []
    for row in rows:
        page_data = {
            "id": row["id"],
            "score": row["score"],
            "friends_count": row.get("friends_count", 0)
        }

        try:
            page_info = get_page_by_id(row["id"])
            if page_info:
                page_data["name"] = page_info.get("name")
                page_data["tags"] = page_info.get("tags", [])
                page_data["post_count"] = len(page_info.get("posts", []))
                page_data["created_at"] = str(page_info.get("created_at"))
        except Exception as e:
            pass

        enriched_results.append(page_data)

    return enriched_results
