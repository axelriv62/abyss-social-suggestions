from src.recommendation.one_hop import recommend_users_1hop, recommend_groups_1hop, recommend_pages_1hop
from src.recommendation.k_hop import recommend_users_khop, recommend_groups_khop, recommend_pages_khop
from src.recommendation.neg_link import recommend_users, recommend_groups, recommend_pages

from src.user_consts import graph

from typing import Dict


def simple_eval(user_id: str, test_data: Dict, top_k: int = 10,
                weights: Dict[str, float] = None, algorithm: str = "1hop",
                k_hop_distance: int = 2) -> Dict:
    """
    Evaluate recommendation system on test data with optional weighted scores.

    :param user_id: User ID to evaluate.
    :param test_data: Dictionary with keys 'users', 'groups', 'pages'.
    :param top_k: Number of recommendations to retrieve.
    :param weights: Optional dict with keys 'friends_weight', 'groups_weight', 'pages_weight'.
    :param algorithm: Algorithm to use ('1hop', 'khop', or 'neglink'). Default: '1hop'.
    :param k_hop_distance: Distance for k-hop algorithm. Default: 2.
    :return: Dictionary with precision, recall, and F1 scores.
    """
    if weights is None:
        weights = {
            'friends_weight': 1/3,
            'groups_weight': 1/3,
            'pages_weight': 1/3
        }

    if algorithm == "1hop":
        recommended_users = recommend_users_1hop(graph, user_id, top_k, weights)
        recommended_groups = recommend_groups_1hop(graph, user_id, top_k, weights)
        recommended_pages = recommend_pages_1hop(graph, user_id, top_k, weights)

    elif algorithm == "khop":
        recommended_users = recommend_users_khop(graph, user_id, k_hop_distance, top_k)
        recommended_groups = recommend_groups_khop(graph, user_id, k_hop_distance, top_k)
        recommended_pages = recommend_pages_khop(graph, user_id, k_hop_distance, top_k)

    elif algorithm == "neg-link":
        recommended_users = recommend_users(graph, str(user_id))
        recommended_groups = recommend_groups(graph, str(user_id))
        recommended_pages = recommend_pages(graph, str(user_id))

    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


    rec_user_ids = {r["id"] for r in recommended_users}
    rec_group_ids = {r["id"] for r in recommended_groups}
    rec_page_ids = {r["id"] for r in recommended_pages}

    expected_users = set(test_data.get("users", []))
    expected_groups = set(test_data.get("groups", []))
    expected_pages = set(test_data.get("pages", []))

    metrics = {
        "users_precision": precision(rec_user_ids, expected_users),
        "groups_precision": precision(rec_group_ids, expected_groups),
        "pages_precision": precision(rec_page_ids, expected_pages),
        "users_recall": recall(rec_user_ids, expected_users),
        "groups_recall": recall(rec_group_ids, expected_groups),
        "pages_recall": recall(rec_page_ids, expected_pages),
        "users_f1": f1_score(rec_user_ids, expected_users),
        "groups_f1": f1_score(rec_group_ids, expected_groups),
        "pages_f1": f1_score(rec_page_ids, expected_pages),
    }

    return metrics


def precision(predicted: set, expected: set) -> float:
    """
    Calculate precision metric.

    Precision = correct items / total predicted items
    """
    if not predicted:
        return 0.0
    return len(predicted.intersection(expected)) / len(predicted)


def recall(predicted: set, expected: set) -> float:
    """
    Calculate recall metric.

    Recall = correct items / total expected items
    """
    if not expected:
        return 0.0
    return len(predicted.intersection(expected)) / len(expected)


def f1_score(predicted: set, expected: set) -> float:
    """
    Calculate F1 score.

    F1 score = harmonic mean of precision and recall
    """
    prec = precision(predicted, expected)
    rec = recall(predicted, expected)

    if prec + rec == 0:
        return 0.0
    return 2 * (prec * rec) / (prec + rec)
