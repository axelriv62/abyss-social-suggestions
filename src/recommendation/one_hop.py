"""
This module handles 1-hop recommendation scenarios for users, groups, and pages.
It uses Jaccard similarity on direct connections (friends, groups, pages).
"""

from .optimization.hyperparam_optimizer import load_best_weights
from .jaccard import jaccard_similarity
from src.mongo.utils.users import get_user_by_id
from src.mongo.utils.groups import get_group_by_id
from src.mongo.utils.pages import get_page_by_id

from typing import List, Dict
from py2neo import Graph


def recommend_users_1hop(graph : Graph, user_id: str, top_k: int = 10, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend users based on mutual friends, common groups, and common pages using Jaccard similarity.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended users with their score, similarity metrics, and MongoDB user info.
    """
    if top_k <= 0:
        return []

    if weights is None:
        weights = load_best_weights('one_hop')

    query = """MATCH (me:User {id: $user_id})
    MATCH (other:User)
    WHERE other.id <> me.id
      AND NOT (me)-[:FRIEND]-(other)
      AND NOT (me)-[:BANNED]-(other)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)
    WITH me, other, collect(DISTINCT f.id) AS my_friends

    OPTIONAL MATCH (other)-[:FRIEND]-(of:User)
    WITH me, other, my_friends, collect(DISTINCT of.id) AS other_friends

    OPTIONAL MATCH (me)-[:MEMBER]->(g:Group)
    WITH me, other, my_friends, other_friends, collect(DISTINCT g.id) AS my_groups

    OPTIONAL MATCH (other)-[:MEMBER]->(og:Group)
    WITH me, other, my_friends, other_friends, my_groups, collect(DISTINCT og.id) AS other_groups

    OPTIONAL MATCH (me)-[:FOLLOWS]->(p:Page)
    WITH me, other, my_friends, other_friends, my_groups, other_groups, collect(DISTINCT p.id) AS my_pages

    OPTIONAL MATCH (other)-[:FOLLOWS]->(op:Page)
    WITH other, my_friends, other_friends, my_groups, other_groups, my_pages, collect(DISTINCT op.id) AS other_pages
    RETURN other.id AS id, my_friends, other_friends, my_groups, other_groups, my_pages, other_pages
    """

    rows = graph.run(query, user_id=user_id).data()
    results = []

    for row in rows:
        friends_similarity = jaccard_similarity(set(row["my_friends"]), set(row["other_friends"]))
        groups_similarity = jaccard_similarity(set(row["my_groups"]), set(row["other_groups"]))
        pages_similarity = jaccard_similarity(set(row["my_pages"]), set(row["other_pages"]))

        score = (
                weights['friends_weight'] * friends_similarity +
                weights['groups_weight'] * groups_similarity +
                weights['pages_weight'] * pages_similarity
        )

        # Enrich with MongoDB user info
        user_data = {
            "id": row["id"],
            "score": score,
            "friends_similarity": friends_similarity,
            "groups_similarity": groups_similarity,
            "pages_similarity": pages_similarity
        }

        try:
            user_info = get_user_by_id(row["id"])
            if user_info:
                user_data["username"] = user_info.get("username")
                user_data["email"] = user_info.get("email")
                user_data["role"] = user_info.get("role")
                user_data["created_at"] = str(user_info.get("created_at"))
        except Exception as e:
            pass  # If enrichment fails, return results without user info

        results.append(user_data)

    results.sort(key=lambda x: (-x["score"], x["id"]))
    return results[:top_k]


def recommend_groups_1hop(graph : Graph, user_id: str, top_k: int = 10, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend groups based on friend membership using Jaccard similarity.
    :param graph: The Neo4j graph instance.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended groups with their score and MongoDB group info.
    """
    if top_k <= 0:
        return []

    if weights is None:
        weights = load_best_weights('one_hop')

    query = """MATCH (me:User {id: $user_id})
    MATCH (g:Group)
    WHERE NOT (me)-[:MEMBER]->(g)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)
    WITH me, g, collect(DISTINCT f.id) AS my_friends

    OPTIONAL MATCH (g)<-[:MEMBER]-(gm:User)
    WITH g, my_friends, collect(DISTINCT gm.id) AS group_members

    RETURN DISTINCT g.id AS id, my_friends, group_members
    """

    rows = graph.run(query, user_id=user_id).data()
    results = []

    for row in rows:
        similarity = jaccard_similarity(set(row["my_friends"]), set(row["group_members"]))
        score = similarity * weights['groups_weight']

        if score > 0:
            group_data = {
                "id": row["id"],
                "score": score,
                "similarity": similarity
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

            results.append(group_data)

    results.sort(key=lambda x: (-x["score"], x["id"]))
    return results[:top_k]


def recommend_pages_1hop(graph : Graph, user_id: str, top_k: int = 10, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend pages based on friends who follow them using Jaccard similarity.
    :param graph: The Neo4j graph instance to run queries against.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended pages with their score and MongoDB page info.
    """
    if top_k <= 0:
        return []

    if weights is None:
        weights = load_best_weights('one_hop')

    query = """MATCH (me:User {id: $user_id})
    MATCH (p:Page)
    WHERE NOT (me)-[:FOLLOWS]->(p)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)
    WITH me, p, collect(DISTINCT f.id) AS my_friends

    OPTIONAL MATCH (p)<-[:FOLLOWS]-(pf:User)
    WITH p, my_friends, collect(DISTINCT pf.id) AS page_followers

    RETURN DISTINCT p.id AS id, my_friends, page_followers
    """

    rows = graph.run(query, user_id=user_id).data()
    results = []

    for row in rows:
        similarity = jaccard_similarity(set(row["my_friends"]), set(row["page_followers"]))
        score = similarity * weights['pages_weight']

        if score > 0:
            page_data = {
                "id": row["id"],
                "score": score,
                "similarity": similarity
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

            results.append(page_data)

    results.sort(key=lambda x: (-x["score"], x["id"]))
    return results[:top_k]
