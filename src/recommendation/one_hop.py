"""
This module handles 1-hop recommendation scenarios for users, groups, and pages.
It uses Jaccard similarity on direct connections (friends, groups, pages).
"""

from typing import List, Dict
from src.recommendation.jaccard import jaccard_similarity
from py2neo import Graph


def recommend_users_1hop(graph : Graph, user_id: str, top_k: int = 10, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend users based on mutual friends, common groups, and common pages using Jaccard similarity.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended users with their score and similarity metrics.
    """
    if top_k <= 0:
        return []

    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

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

        results.append({
            "id": row["id"],
            "score": score,
            "friends_similarity": friends_similarity,
            "groups_similarity": groups_similarity,
            "pages_similarity": pages_similarity
        })

    results.sort(key=lambda x: (-x["score"], x["id"]))
    return results[:top_k]


def recommend_groups_1hop(graph : Graph, user_id: str, top_k: int = 10, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend groups based on friend membership using Jaccard similarity.
    :param graph: The Neo4j graph instance.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended groups with their score.
    """
    if top_k <= 0:
        return []

    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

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
            results.append({
                "id": row["id"],
                "score": score,
                "similarity": similarity
            })

    results.sort(key=lambda x: (-x["score"], x["id"]))
    return results[:top_k]


def recommend_pages_1hop(graph : Graph, user_id: str, top_k: int = 10, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Recommend pages based on friends who follow them using Jaccard similarity.
    :param graph: The Neo4j graph instance to run queries against.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended pages with their score.
    """
    if top_k <= 0:
        return []

    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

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
            results.append({
                "id": row["id"],
                "score": score,
                "similarity": similarity
            })

    results.sort(key=lambda x: (-x["score"], x["id"]))
    return results[:top_k]


# example usage for groups
graph = Graph("bolt://localhost:7687", auth=("neo4j", "password"))
user_id = "69c4444bfa57d91b0064a1c1"
recommended_groups = recommend_groups_1hop(graph, user_id, top_k=5)
print("Recommended Groups:")
for rec in recommended_groups:
    print(f"Group ID: {rec['id']}, Score: {rec['score']:.4f}, Similarity: {rec['similarity']:.4f}")
