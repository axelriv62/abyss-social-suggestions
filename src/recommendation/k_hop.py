from typing import Dict, List, Any
from .jaccard import jaccard_similarity


def recommend_users_khop(driver: Any, user_id: int, k_hop: int = 2, top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Recommend users using k-hop neighborhood and Jaccard similarity on:
    - mutual friends
    - common groups
    - common pages

    Parameters:
        driver: Neo4j driver
        user_id: target user id
        k_hop: max hop distance in FRIEND graph
        top_k: number of recommendations returned
    """
    if top_k <= 0 or k_hop <= 0:
        return []

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (me)-[:FRIEND*1..$k_hop]-(other:User)
    WHERE other.id <> me.id
      AND NOT (me)-[:FRIEND]-(other)
      AND NOT (me)-[:BANNED]-(other)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)
    WITH me, other, collect(DISTINCT f.id) AS my_friends

    OPTIONAL MATCH (other)-[:FRIEND]-(of:User)
    WITH me, other, my_friends, collect(DISTINCT of.id) AS other_friends

    OPTIONAL MATCH (me)-[:MEMBER_OF]->(g:Group)
    WITH me, other, my_friends, other_friends, collect(DISTINCT g.id) AS my_groups

    OPTIONAL MATCH (other)-[:MEMBER_OF]->(og:Group)
    WITH me, other, my_friends, other_friends, my_groups, collect(DISTINCT og.id) AS other_groups

    OPTIONAL MATCH (me)-[:FOLLOWS]->(p:Page)
    WITH me, other, my_friends, other_friends, my_groups, other_groups, collect(DISTINCT p.id) AS my_pages

    OPTIONAL MATCH (other)-[:FOLLOWS]->(op:Page)
    WITH me, other, my_friends, other_friends, my_groups, other_groups, my_pages, collect(DISTINCT op.id) AS other_pages

    RETURN DISTINCT
        other.id AS id,
        my_friends,
        other_friends,
        my_groups,
        other_groups,
        my_pages,
        other_pages
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id, k_hop=k_hop)
        results = []

        for row in rows:
            friends_similarity = jaccard_similarity(set(row["my_friends"]), set(row["other_friends"]))
            groups_similarity = jaccard_similarity(set(row["my_groups"]), set(row["other_groups"]))
            pages_similarity = jaccard_similarity(set(row["my_pages"]), set(row["other_pages"]))

            score = (friends_similarity + groups_similarity + pages_similarity) / 3

            results.append({
                "id": row["id"],
                "score": score,
                "friends_similarity": friends_similarity,
                "groups_similarity": groups_similarity,
                "pages_similarity": pages_similarity
            })

        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top_k]


def recommend_groups_khop(driver: Any, user_id: int, k_hop: int = 2, top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Recommend groups using k-hop friendship neighborhood and Jaccard similarity on:
    - users reachable within k hops
    - members of the group
    """
    if top_k <= 0 or k_hop <= 0:
        return []

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (g:Group)
    WHERE NOT (me)-[:MEMBER_OF]->(g)

    OPTIONAL MATCH (me)-[:FRIEND*1..$k_hop]-(f:User)
    WITH me, g, collect(DISTINCT f.id) AS my_khop_users

    OPTIONAL MATCH (g)<-[:MEMBER_OF]-(gm:User)
    WITH g, my_khop_users, collect(DISTINCT gm.id) AS group_members

    RETURN DISTINCT g.id AS id, my_khop_users, group_members
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id, k_hop=k_hop)
        results = []

        for row in rows:
            similarity = jaccard_similarity(set(row["my_khop_users"]), set(row["group_members"]))

            if similarity > 0:
                results.append({
                    "id": row["id"],
                    "score": similarity,
                    "similarity": similarity
                })

        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top_k]


def recommend_pages_khop(driver: Any, user_id: int, k_hop: int = 2, top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Recommend pages using k-hop friendship neighborhood and Jaccard similarity on:
    - users reachable within k hops
    - followers of the page
    """
    if top_k <= 0 or k_hop <= 0:
        return []

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (p:Page)
    WHERE NOT (me)-[:FOLLOWS]->(p)

    OPTIONAL MATCH (me)-[:FRIEND*1..$k_hop]-(f:User)
    WITH me, p, collect(DISTINCT f.id) AS my_khop_users

    OPTIONAL MATCH (p)<-[:FOLLOWS]-(pf:User)
    WITH p, my_khop_users, collect(DISTINCT pf.id) AS page_followers

    RETURN DISTINCT p.id AS id, my_khop_users, page_followers
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id, k_hop=k_hop)
        results = []

        for row in rows:
            similarity = jaccard_similarity(set(row["my_khop_users"]), set(row["page_followers"]))

            if similarity > 0:
                results.append({
                    "id": row["id"],
                    "score": similarity,
                    "similarity": similarity
                })

        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top_k]