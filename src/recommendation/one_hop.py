from typing import Dict, List, Any
from .jaccard import jaccard_similarity

def recommend_users_1hop(driver: Any, user_id: int, top_k: int = 10) -> List[Dict[str, int]]:
    """
    Recommend users using Jaccard similarity on:
    - mutual friends
    - common groups
    - common pages
    """
    if top_k <= 0:
        return []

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

    with driver.session() as session:
        rows = session.run(query, user_id=user_id)
        results = []

        for row in rows:
            friends_similarity = jaccard_similarity(set(row["my_friends"]), set(row["other_friends"]))
            groups_similarity = jaccard_similarity(set(row["my_groups"]), set(row["other_groups"]))
            pages_similarity = jaccard_similarity(set(row["my_pages"]), set(row["other_pages"]))

            # Score moyen des trois similarités
            score = (friends_similarity + groups_similarity + pages_similarity) / 3

            results.append({
                "id": row["id"],
                "score": score,
                "friends_similarity": friends_similarity,
                "groups_similarity": groups_similarity,
                "pages_similarity": pages_similarity
            })

        # Triez par score décroissant, puis par id croissant
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top_k]


def recommend_groups_1hop(driver: Any, user_id: int, top_k: int = 10) -> List[Dict[str, int]]:
    """
    Recommend groups using Jaccard similarity on:
    - friends who are members of the group
    """
    if top_k <= 0:
        return []

    query = """MATCH (me:User {id: $user_id})
    MATCH (g:Group)
    WHERE NOT (me)-[:MEMBER]->(g)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)
    WITH me, g, collect(DISTINCT f.id) AS my_friends

    OPTIONAL MATCH (g)<-[:MEMBER]-(gm:User)
    WITH g, my_friends, collect(DISTINCT gm.id) AS group_members
    RETURN g.id AS id, my_friends, group_members
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id)
        results = []

        for row in rows:
            # Jaccard similarity entre amis et membres du groupe
            similarity = jaccard_similarity(set(row["my_friends"]), set(row["group_members"]))

            if similarity > 0:
                results.append({
                    "id": row["id"],
                    "score": similarity,
                    "similarity": similarity
                })

        # Triez par score décroissant, puis par id croissant
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top_k]


def recommend_pages_1hop(driver: Any, user_id: int, top_k: int = 10) -> List[Dict[str, int]]:
    """
    Recommend pages using Jaccard similarity on:
    - friends who follow the page
    """
    if top_k <= 0:
        return []

    query = """MATCH (me:User {id: $user_id})
    MATCH (p:Page)
    WHERE NOT (me)-[:FOLLOWS]->(p)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)
    WITH me, p, collect(DISTINCT f.id) AS my_friends

    OPTIONAL MATCH (p)<-[:FOLLOWS]-(pf:User)
    WITH p, my_friends, collect(DISTINCT pf.id) AS page_followers
    RETURN p.id AS id, my_friends, page_followers
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id)
        results = []

        for row in rows:
            # Jaccard similarity entre amis et followers de la page
            similarity = jaccard_similarity(set(row["my_friends"]), set(row["page_followers"]))

            if similarity > 0:
                results.append({
                    "id": row["id"],
                    "score": similarity,
                    "similarity": similarity
                })

        # Triez par score décroissant, puis par id croissant
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top_k]
