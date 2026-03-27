import os
import sys
"""FastAPI endpoints for graph-based recommendation features.

This module exposes user, group, and page recommendations using three
strategies: one-hop traversal, k-hop traversal, and negative-link scoring.
"""

from fastapi import FastAPI, Query
from neo4j import GraphDatabase
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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

from recommendation.neg_link import (
    recommend_users,
    recommend_groups,
    recommend_pages,
)
from recommendation.union import (
    recommend_users_union,
    recommend_groups_union,
    recommend_pages_union,
)

app = FastAPI(title="Recommendation API")

@app.get("/")
def root():
    """Health-check endpoint to confirm that the API is running."""
    return {"message": "API running"}


# One-hop recommendations use direct neighborhood expansion.
@app.get("/recommend/users/1hop/{user_id}")
def api_recommend_users_1hop(
    user_id: str,
    top_k: int = Query(10, ge=1),
):
    """Return top user recommendations for a user using a 1-hop strategy."""
    return recommend_users_1hop(consts.graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/groups/1hop/{user_id}")
def api_recommend_groups_1hop(
    user_id: str,
    top_k: int = Query(10, ge=1),
):
    """Return top group recommendations for a user using a 1-hop strategy."""
    return recommend_groups_1hop(consts.graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/pages/1hop/{user_id}")
def api_recommend_pages_1hop(
    user_id: str,
    top_k: int = Query(10, ge=1),
):
    """Return top page recommendations for a user using a 1-hop strategy."""
    return recommend_pages_1hop(consts.graph, user_id=user_id, top_k=top_k)


# K-hop recommendations expand the search radius in the social graph.
@app.get("/recommend/users/khop/{user_id}")
def api_recommend_users_khop(
    user_id: str,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1),
):
    """Return top user recommendations using a configurable k-hop strategy."""
    return recommend_users_khop(consts.graph, user_id=user_id, k_hop=k_hop, top_k=top_k)


@app.get("/recommend/groups/khop/{user_id}")
def api_recommend_groups_khop(
    user_id: str,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1),
):
    """Return top group recommendations using a configurable k-hop strategy."""
    return recommend_groups_khop(consts.graph, user_id=user_id, k_hop=k_hop, top_k=top_k)


@app.get("/recommend/pages/khop/{user_id}")
def api_recommend_pages_khop(
    user_id: str,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1),
):
    """Return top page recommendations using a configurable k-hop strategy."""
    return recommend_pages_khop(consts.graph, user_id=user_id, k_hop=k_hop, top_k=top_k)


# Negative-link recommendations rely on an alternative scoring approach.
@app.get("/recommend/users/neg_link/{user_id}")
def api_recommend_users_neg_link(
    user_id: str,
    top_k: int = Query(10, ge=1),
):
    """Return top user recommendations using the negative-link algorithm."""
    return recommend_users(consts.graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/groups/neg_link/{user_id}")
def api_recommend_groups_neg_link(
    user_id: str,
    top_k: int = Query(10, ge=1),
):
    """Return top group recommendations using the negative-link algorithm."""
    return recommend_groups(consts.graph, user_id=user_id, top_k=top_k)


@app.get("/recommend/pages/neg_link/{user_id}")
def api_recommend_pages_neg_link(
    user_id: str,
    top_k: int = Query(10, ge=1),
):
    """Return top page recommendations using the negative-link algorithm."""
    return recommend_pages(consts.graph, user_id=user_id, top_k=top_k)

@app.get("/recommend/users/union/{user_id}")
def api_recommend_users_union(
    user_id: str,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1),
):
    """Return top user recommendations by combining all strategies."""
    return recommend_users_union(consts.graph, user_id=user_id, k_hop=k_hop, top_k=top_k)

@app.get("/recommend/groups/union/{user_id}")
def api_recommend_groups_union(
    user_id: str,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1),
):
    """Return top group recommendations by combining all strategies."""
    return recommend_groups_union(consts.graph, user_id=user_id, k_hop=k_hop, top_k=top_k)

@app.get("/recommend/pages/union/{user_id}")
def api_recommend_pages_union(
    user_id: str,
    k_hop: int = Query(2, ge=1),
    top_k: int = Query(10, ge=1),
):
    """Return top page recommendations by combining all strategies."""
    return recommend_pages_union(consts.graph, user_id=user_id, k_hop=k_hop, top_k=top_k)
