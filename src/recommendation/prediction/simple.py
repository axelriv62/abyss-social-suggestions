from typing import Dict, List, Any, Tuple
from ..one_hop import recommend_users_1hop, recommend_groups_1hop, recommend_pages_1hop


def simple_eval(
        driver: Any,
        user_id: int,
        test_data: Dict[str, List[int]],
        top_k: int = 10
) -> Dict[str, float]:
    """
    Evaluate predictions using a simple test set.

    Args:
        driver: Neo4j driver
        user_id: ID of the user to evaluate
        test_data: Dictionary containing expected data
                   {"users": [id1, id2], "groups": [id1], "pages": [id1, id2, id3]}
        top_k: Number of recommendations to return

    Returns:
        Dictionary with precision metrics for each type
    """
    recommended_users = recommend_users_1hop(driver, user_id, top_k)
    recommended_groups = recommend_groups_1hop(driver, user_id, top_k)
    recommended_pages = recommend_pages_1hop(driver, user_id, top_k)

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
