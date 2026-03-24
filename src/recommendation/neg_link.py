"""
This module handles recommendation scenarios for users, groups, and pages.
It uses weighted scoring based on common friends, shared tags, and filters out negative links.
"""

from src.neo4j.init import graph


def recommend_users(user_id: str, limit: int = 5) -> list:
    """
    Recommend new friends based on common friends, groups, and pages.
    Excludes existing friends and users banned by the current user.
    :param user_id: The identifier of the user (string).
    :param limit: The maximum number of recommendations to return (int).
    :return: List of recommended users with their total score.
    """
    query = """
    MATCH (me:User {id: $uid})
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

    // WEIGHTED SCORE: Friends (3), Groups (2), Pages (1)
    RETURN others.id AS user_id, 
           others.username AS username,
           (shared_friends * 3 + shared_groups * 2 + shared_pages * 1) AS score
    ORDER BY score DESC
    LIMIT $limit
    """
    return graph.run(query, uid=user_id, limit=limit).data()


def recommend_groups(user_id: str, limit: int = 5) -> list:
    """
    Recommend groups based on friends' membership and common tags.
    :param user_id: The identifier of the user (string).
    :param limit: The maximum number of recommendations to return (int).
    :return: List of recommended groups with their score.
    """
    query = """
    MATCH (me:User {id: $uid})
    MATCH (target_g:Group)
    WHERE NOT (me)-[:MEMBER]->(target_g)

    // 1. Friends already in the group
    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)-[:MEMBER]->(target_g)

    // 2. Common tags with groups the user is already in
    OPTIONAL MATCH (me)-[:MEMBER]->(my_g:Group)
    WITH target_g, f, my_g,
         [t IN target_g.tags WHERE t IN my_g.tags] AS common_tags

    WITH target_g, 
         count(DISTINCT f) AS friends_count,
         size(common_tags) AS tag_score

    WHERE friends_count > 0 OR tag_score > 0

    // WEIGHTED SCORE: Friends (5 per friend), Tag similarity (2 per common tag)
    RETURN target_g.id AS group_id, 
           target_g.name AS name,
           (friends_count * 5 + tag_score * 2) AS score
    ORDER BY score DESC
    LIMIT $limit
    """
    return graph.run(query, uid=user_id, limit=limit).data()


def recommend_pages(user_id: str, limit: int = 5) -> list:
    """
    Recommend pages based on friends' follows and common tags.
    :param user_id: The identifier of the user (string).
    :param limit: The maximum number of recommendations to return (int).
    :return: List of recommended pages with their score.
    """
    query = """
    MATCH (me:User {id: $uid})
    MATCH (target_p:Page)
    WHERE NOT (me)-[:FOLLOWS]->(target_p)

    // 1. Friends following the page
    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)-[:FOLLOWS]->(target_p)

    // 2. Common tags with pages the user already follows
    OPTIONAL MATCH (me)-[:FOLLOWS]->(my_p:Page)
    WITH target_p, f, my_p,
         [t IN target_p.tags WHERE t IN my_p.tags] AS common_tags

    WITH target_p, 
         count(DISTINCT f) AS friends_count,
         size(common_tags) AS tag_score

    WHERE friends_count > 0 OR tag_score > 0

    // WEIGHTED SCORE: Friends (5 per friend), Tag similarity (2 per common tag)
    RETURN target_p.id AS page_id, 
           target_p.name AS name,
           (friends_count * 5 + tag_score * 2) AS score
    ORDER BY score DESC
    LIMIT $limit
    """
    return graph.run(query, uid=user_id, limit=limit).data()