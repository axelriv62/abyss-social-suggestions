from src import user_consts as consts
from py2neo import Graph
import random
from faker import Faker

fake = Faker()

# Login
graph = Graph(consts.NEO4J_URI)

NUM_USERS = 30
NUM_GROUPS = 8
NUM_PAGES = 8


# ------------------ RESET ------------------
def reset_db():
    graph.run("MATCH (n) DETACH DELETE n")


# ------------------ FAKER ------------------
def generate_groups():
    groups = []
    for i in range(NUM_GROUPS):
        graph.run(
            "CREATE (:Group {id: $id, name: $name})",
            id=i,
            name=fake.word()
        )
        groups.append(i)
    return groups


def generate_pages():
    pages = []
    for i in range(NUM_PAGES):
        graph.run(
            "CREATE (:Page {id: $id, name: $name})",
            id=i,
            name=fake.word()
        )
        pages.append(i)
    return pages


def generate_users(groups, pages):
    users = []

    for i in range(NUM_USERS):
        graph.run(
            "CREATE (:User {id: $id, username: $username, role: $role, profilePicture: null})",
            id=i,
            username=fake.user_name(),
            role="ADMIN" if random.random() < 0.2 else "USER"
        )
        users.append(i)

    for user in users:
        # FRIENDS
        friends = random.sample(users, k=random.randint(1, 3))
        for f in friends:
            if f != user:
                graph.run("""
                    MATCH (u1:User {id: $id1}), (u2:User {id: $id2})
                    MERGE (u1)-[:FRIEND]->(u2)
                """, id1=user, id2=f)

        # GROUPS
        for g in random.sample(groups, k=random.randint(1, 2)):
            graph.run("""
                MATCH (u:User {id: $uid}), (g:Group {id: $gid})
                CREATE (u)-[:MEMBER]->(g)
            """, uid=user, gid=g)

        # PAGES
        for p in random.sample(pages, k=random.randint(1, 2)):
            graph.run("""
                MATCH (u:User {id: $uid}), (p:Page {id: $pid})
                CREATE (u)-[:FOLLOWS]->(p)
            """, uid=user, pid=p)


def seed_faker():
    print("Seeding faker data...")

    groups = generate_groups()
    pages = generate_pages()
    generate_users(groups, pages)


# ------------------ MAIN ------------------
def main():
    print("Reset DB...")
    reset_db()
    seed_faker()
    print("Done ✅")


if __name__ == "__main__":
    main()