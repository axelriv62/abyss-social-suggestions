"""
This module handles negative link recommendation scenarios for users, groups, and pages.
It uses weighted scoring based on common friends, shared connections with optional weight support.
"""

from typing import List, Dict
from py2neo import Graph

def recommend_users(graph: Graph, user_id: str, top_k: int = 10,
                    weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend new friends based on weighted scoring of common friends, groups, and pages.
    Excludes existing friends and users banned by the current user.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight'.
    :return: List of recommended users with their total score.
    """
    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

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
           others.username AS username,
           (shared_friends * $friends_weight + shared_groups * $groups_weight + shared_pages * $pages_weight) AS score
    ORDER BY score DESC
    LIMIT $top_k
    """

    return graph.run(query,
                     user_id=user_id,
                     top_k=top_k,
                     friends_weight=weights['friends_weight'],
                     groups_weight=weights['groups_weight'],
                     pages_weight=weights['pages_weight']).data()


def recommend_groups(graph: Graph, user_id: str, top_k: int = 10,
                     weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend groups based on friends' membership.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with 'friends_weight', 'groups_weight', 'pages_weight'.
    :return: List of recommended groups with their score.
    """
    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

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
           target_g.name AS name,
           (friends_count * $groups_weight) AS score
    ORDER BY score DESC
    LIMIT $top_k
    """

    return graph.run(query,
                     user_id=user_id,
                     top_k=top_k,
                     groups_weight=weights['groups_weight']).data()


def recommend_pages(graph: Graph, user_id: str, top_k: int = 10,
                    weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend pages based on friends' follows.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with 'friends_weight', 'groups_weight', 'pages_weight'.
    :return: List of recommended pages with their score.
    """
    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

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
           target_p.name AS name,
           (friends_count * $pages_weight) AS score
    ORDER BY score DESC
    LIMIT $top_k
    """

    return graph.run(query,
                     user_id=user_id,
                     top_k=top_k,
                     pages_weight=weights['pages_weight']).data()
