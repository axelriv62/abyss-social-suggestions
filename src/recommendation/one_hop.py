from typing import Dict, List, Any


def recommend_users_1hop(driver: Any, user_id: int, top_k: int = 10) -> List[Dict[str, int]]:
    """
    Recommend users using:
    score = 3 * mutual_friends + 2 * common_groups + 1 * common_pages

    Excludes:
    - self
    - already friends
    - banned users (both directions)
    """
    if top_k <= 0:
        return []

    query = """MATCH (me:User {id: $user_id})
    MATCH (other:User)
    WHERE other.id <> me.id
      AND NOT (me)-[:FRIEND]-(other)
      AND NOT (me)-[:BANNED]-(other)

    OPTIONAL MATCH (me)-[:FRIEND]-(mf:User)-[:FRIEND]-(other)
    WITH me, other, count(DISTINCT mf) AS mutual_friends

    OPTIONAL MATCH (me)-[:MEMBER]->(g:Group)<-[:MEMBER]-(other)
    WITH me, other, mutual_friends, count(DISTINCT g) AS common_groups

    OPTIONAL MATCH (me)-[:FOLLOWS]->(p:Page)<-[:FOLLOWS]-(other)
    WITH other, mutual_friends, common_groups, count(DISTINCT p) AS common_pages

    WITH
      other.id AS id,
      mutual_friends,
      common_groups,
      common_pages,
      (3 * mutual_friends + 2 * common_groups + common_pages) AS score
    WHERE score > 0
    RETURN id, score, mutual_friends, common_groups, common_pages
    ORDER BY score DESC, id ASC
    LIMIT $top_k
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id, top_k=top_k)
        return [dict(r) for r in rows]


def recommend_groups_1hop(driver: Any, user_id: int, top_k: int = 10) -> List[Dict[str, int]]:
    """
    Recommend groups using:
    score = 3 * friends_in_group

    Excludes groups where user is already a member.
    """
    if top_k <= 0:
        return []

    query = """MATCH (me:User {id: $user_id})
    MATCH (g:Group)
    WHERE NOT (me)-[:MEMBER]->(g)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)-[:MEMBER]->(g)
    WITH g, count(DISTINCT f) AS friends_in_group

    WITH g.id AS id, friends_in_group, (3 * friends_in_group) AS score
    WHERE score > 0
    RETURN id, score, friends_in_group
    ORDER BY score DESC, id ASC
    LIMIT $top_k
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id, top_k=top_k)
        return [dict(r) for r in rows]


def recommend_pages_1hop(driver: Any, user_id: int, top_k: int = 10) -> List[Dict[str, int]]:
    """
    Recommend pages using:
    score = 3 * friends_follow_page

    Excludes pages already followed by the user.
    """
    if top_k <= 0:
        return []

    query = """
    MATCH (me:User {id: $user_id})
    MATCH (p:Page)
    WHERE NOT (me)-[:FOLLOWS]->(p)

    OPTIONAL MATCH (me)-[:FRIEND]-(f:User)-[:FOLLOWS]->(p)
    WITH p, count(DISTINCT f) AS friends_follow_page

    WITH p.id AS id, friends_follow_page, (3 * friends_follow_page) AS score
    WHERE score > 0
    RETURN id, score, friends_follow_page
    ORDER BY score DESC, id ASC
    LIMIT $top_k
    """

    with driver.session() as session:
        rows = session.run(query, user_id=user_id, top_k=top_k)
        return [dict(r) for r in rows]
