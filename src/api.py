from fastapi import FastAPI, Query
from neo4j import GraphDatabase
import user_consts as consts
from recommendation.one_hop import (
    recommend_users_1hop,
    recommend_groups_1hop,
    recommend_pages_1hop,
)
from recommendation.k_hop import (
    recommend_users_khop,
    recommend_groups_khop,
    recommend_pages_khop,
)

app = FastAPI(title="Recommendation API")

graph = GraphDatabase.driver(
 consts.NEO4J_URI,
 auth=(consts.NEO4J_USER, consts.NEO4J_PASSWORD),
)


@app.get("/")
def root():
    return {"message": "API running"}


@app.get("/recommend/users/1hop/{user_id}")
def api_recommend_users_1hop(
    user_id: int,
    top_k: int = Query(10, ge=1)
):
    return recommend_users_1hop(graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/groups/1hop/{user_id}")
def api_recommend_groups_1hop(
    user_id: int,
    top_k: int = Query(10, ge=1)
):
    return recommend_groups_1hop(graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/pages/1hop/{user_id}")
def api_recommend_pages_1hop(
    user_id: int,
    top_k: int = Query(10, ge=1)
):
    return recommend_pages_1hop(graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/users/khop/{user_id}")
def api_recommend_users_khop(
    user_id: int,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1)
):
    return recommend_users_khop(graph, user_id=user_id, k_hop=k_hop, top_k=top_k)


@app.get("/recommend/groups/khop/{user_id}")
def api_recommend_groups_khop(
    user_id: int,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1)
):
    return recommend_groups_khop(graph, user_id=user_id, k_hop=k_hop, top_k=top_k)


@app.get("/recommend/pages/khop/{user_id}")
def api_recommend_pages_khop(
    user_id: int,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1)
):
    return recommend_pages_khop(graph, user_id=user_id, k_hop=k_hop, top_k=top_k)