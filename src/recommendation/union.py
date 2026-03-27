"""
This module provides functions to combine recommendations from multiple methods (1-hop, k-hop, and negative link) for users, groups, and pages.
Each function retrieves recommendations from the three methods, combines them while removing duplicates, and sorts them based on a scoring mechanism to return the top K recommendations.
"""

from .one_hop import recommend_users_1hop, recommend_groups_1hop, recommend_pages_1hop
from .k_hop import recommend_users_khop, recommend_groups_khop, recommend_pages_khop
from .neg_link import recommend_users, recommend_groups, recommend_pages
from py2neo import Graph
from typing import List, Dict

def recommend_users_union(graph: Graph, user_id: str, top_k: int = 10, k_hop: int = 2, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Combine recommendations from 1-hop, k-hop, and negative link methods for users.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param k_hop: Maximum hop distance in FRIEND graph for k-hop method (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended users with their score and similarity metrics.
    """
    rec_1hop = recommend_users_1hop(graph, user_id, top_k, weights)
    rec_khop = recommend_users_khop(graph, user_id, k_hop=k_hop, top_k=top_k, weights=weights)
    rec_neg_link = recommend_users(graph, user_id, top_k, weights=weights)

    # Combine and sort by score
    combined = {rec['id']: rec for rec in rec_1hop + rec_khop + rec_neg_link}
    sorted_recs = sorted(combined.values(), key=lambda x: x.get('score', 0), reverse=True)

    # Return top_k recommendations
    return sorted_recs[:top_k]

def recommend_groups_union(graph: Graph, user_id: str, top_k: int = 10, k_hop: int = 2, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Combine recommendations from 1-hop, k-hop, and negative link methods for groups.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended groups with their score and similarity metrics.
    """
    rec_1hop = recommend_groups_1hop(graph, user_id, top_k, weights)
    rec_khop = recommend_groups_khop(graph, user_id, k_hop=k_hop, top_k=top_k, weights=weights)
    rec_neg_link = recommend_groups(graph, user_id, top_k, weights=weights)

    # Combine and sort by score
    combined = {rec['id']: rec for rec in rec_1hop + rec_khop + rec_neg_link}
    sorted_recs = sorted(combined.values(), key=lambda x: x.get('score', 0), reverse=True)

    # Return top_k recommendations
    return sorted_recs[:top_k]

def recommend_pages_union(graph: Graph, user_id: str, top_k: int = 10, k_hop: int = 2, weights: Dict[str, float] = None) -> List[Dict]:
    """
    Combine recommendations from 1-hop, k-hop, and negative link methods for pages.
    :param graph: The Neo4j graph instance to query.
    :param user_id: The identifier of the user (string).
    :param top_k: The maximum number of recommendations to return (int).
    :param k_hop: Maximum hop distance in FRIEND graph for k-hop method (int).
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight' for weighted scoring.
    :return: List of recommended pages with their score and similarity metrics.
    """
    rec_1hop = recommend_pages_1hop(graph, user_id, top_k, weights)
    rec_khop = recommend_pages_khop(graph, user_id, k_hop=k_hop, top_k=top_k, weights=weights)
    rec_neg_link = recommend_pages(graph, user_id, top_k, weights=weights)

    # Combine and sort by score
    combined = {rec['id']: rec for rec in rec_1hop + rec_khop + rec_neg_link}
    sorted_recs = sorted(combined.values(), key=lambda x: x.get('score', 0), reverse=True)

    # Return top_k recommendations
    return sorted_recs[:top_k]