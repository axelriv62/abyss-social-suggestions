"""
Hyperparameter optimization for Jaccard similarity weights in recommendation algorithms.
"""

from typing import Dict, Callable, List, Tuple
import itertools
import json
import os


class JaccardWeightOptimizer:
    """
    Optimizer to find the best weights for Jaccard similarity components.

    The weights control how much each similarity metric (friends, groups, pages)
    contributes to the final recommendation score.
    """

    def __init__(self, algorithm: str,  weight_range: Tuple[float, float] = (0.0, 1.0), num_steps: int = 5) -> None:
        """
        Initialize the optimizer.
        :param algorithm: The recommendation algorithm to optimize for ('1hop', 'khop', etc.).
        :param weight_range: Tuple of (min, max) values for each weight (default: 0.0 to 1.0).
        :param num_steps: Number of discrete steps to test between min and max.
        """
        self.algorithm = algorithm
        self.weight_range = weight_range
        self.num_steps = num_steps
        self.best_weights = None
        self.best_score = -1.0
        self.optimization_history = []

    def generate_weight_combinations(self) -> List[Dict[str, float]]:
        """
        Generate all possible weight combinations for testing.
        :return: List of weight dictionaries.
        """
        # Create a grid of weights for friends, groups, and pages
        min_val, max_val = self.weight_range
        step = (max_val - min_val) / (self.num_steps - 1) if self.num_steps > 1 else 0

        # Generate values from min to max
        values = [min_val + step * i for i in range(self.num_steps)]

        combinations = []
        for friends_w, groups_w, pages_w in itertools.product(values, repeat=3):
            # Only consider normalized weights that sum to 1
            total = friends_w + groups_w + pages_w
            if total > 0:  # Avoid division by zero
                combinations.append({
                    'friends_weight': friends_w / total,
                    'groups_weight': groups_w / total,
                    'pages_weight': pages_w / total,
                    'raw_sum': total
                })

        return combinations

    def evaluate_weights(self, weights: Dict[str, float],
                         test_data_func: Callable, user_id: str,
                         top_k: int = 10) -> float:
        """
        Evaluate a set of weights by computing F1 score.
        :param weights: Dictionary with 'friends_weight', 'groups_weight', 'pages_weight'.
        :param test_data_func: Function that returns test data for a user.
        :param user_id: User ID to evaluate.
        :param top_k: Number of recommendations to retrieve.
        :return: F1 score for the evaluation.
        """
        # Get test data for this user
        test_data = test_data_func(user_id)
        if not test_data:
            return 0.0

        # Evaluate using weighted recommendations
        from recommendation.prediction.simple import simple_eval
        result = simple_eval(
            user_id=user_id,
            test_data=test_data,
            top_k=top_k,
            weights=weights,
            algorithm=self.algorithm
        )

        # Compute average F1 score across all recommendation types
        f1_scores = [
            result.get('users_f1', 0.0),
            result.get('groups_f1', 0.0),
            result.get('pages_f1', 0.0),
        ]

        return sum(f1_scores) / len(f1_scores)

    def optimize(self, test_data_func: Callable, user_ids: List[str],
                 top_k: int = 10) -> Dict:
        """
        Find optimal weights using grid search.

        :param test_data_func: Function that returns test data for a user ID.
        :param user_ids: List of user IDs to evaluate on.
        :param top_k: Number of recommendations to retrieve.
        :return: Dictionary with best weights and scores.
        """
        weight_combinations = self.generate_weight_combinations()
        self.optimization_history = []

        for weights in weight_combinations:
            # Evaluate on multiple users and average
            scores = []
            for user_id in user_ids:
                score = self.evaluate_weights(weights, test_data_func, user_id, top_k)
                scores.append(score)

            avg_score = sum(scores) / len(scores) if scores else 0.0

            # Record this evaluation
            self.optimization_history.append({
                'weights': weights.copy(),
                'avg_score': avg_score,
                'scores': scores
            })

            # Update best if this is better
            if avg_score > self.best_score:
                self.best_score = avg_score
                self.best_weights = {
                    'friends_weight': weights['friends_weight'],
                    'groups_weight': weights['groups_weight'],
                    'pages_weight': weights['pages_weight']
                }

        return {
            'best_weights': self.best_weights,
            'best_score': self.best_score,
            'history': self.optimization_history
        }

    def get_best_weights(self) -> Dict[str, float]:
        """Get the best weights found during optimization."""
        return self.best_weights or {
            'friends_weight': 1 / 3,
            'groups_weight': 1 / 3,
            'pages_weight': 1 / 3
        }


def replace_weights_config_if_needed(algorithm: str, weights: Dict[str, float], score: float) -> None:
    """
    Replace the weights configuration in the database for a given algorithm.
    :param algorithm: The recommendation algorithm to update ('1hop', 'khop', etc.).
    :param weights: Dictionary with 'friends_weight', 'groups_weight', 'pages_weight'.
    :param score: The score associated with these weights (for logging).
    """
    # Load existing best weights from file
    best_weights_path = "best_weights.json"
    if os.path.exists(best_weights_path):
        with open(best_weights_path, "r") as f:
            best_weights_data = json.load(f)
    else:
        best_weights_data = {}

    # Check if the new score is better than the current best for this algorithm
    if algorithm in best_weights_data:
        current_score = best_weights_data[algorithm].get("score", 0)
    else:
        current_score = 0

    if score > current_score:
        # Update the best weights for this algorithm
        best_weights_data[algorithm] = {
            "score": score,
            "weights": weights
        }

        # Write the updated best weights back to the file
        with open(best_weights_path, "w") as fw:
            json.dump(best_weights_data, fw, indent=2)
        print(f"\n✓ Updated {algorithm} weights in best_weights.json!")
    else:
        print(f"\n✓ Current best score for {algorithm} is not better than existing best.")


def load_best_weights(algorithm_name: str) -> Dict[str, float]:
    """
    Load optimal weights from best_weights.json file.
    Falls back to equal weights (1/3 each) if file doesn't exist or key is missing.

    :param algorithm_name: The algorithm name (e.g., 'k_hop')
    :return: Dictionary with 'friends_weight', 'groups_weight', 'pages_weight'
    """
    default_weights = {
        'friends_weight': 1 / 3,
        'groups_weight': 1 / 3,
        'pages_weight': 1 / 3
    }

    try:
        json_path = os.path.join(os.path.dirname(__file__), 'best_weights.json')

        if not os.path.exists(json_path):
            return default_weights

        with open(json_path, 'r') as f:
            best_weights_data = json.load(f)

        if algorithm_name in best_weights_data:
            return best_weights_data[algorithm_name].get('weights', default_weights)
        else:
            return default_weights

    except Exception as e:
        print(f"Error loading best weights for {algorithm_name}: {e}")
        return default_weights