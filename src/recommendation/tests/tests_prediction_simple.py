from unittest.mock import MagicMock, patch
from src.recommendation.prediction.simple import (
    simple_eval,
    precision,
    recall,
    f1_score,
)


class TestPrecision:
    """Tests for _precision function."""

    def test_precision_empty_predicted(self):
        """Test precision when no predictions are made."""
        assert precision(set(), {1, 2, 3}) == 0.0

    def test_precision_empty_expected(self):
        """Test precision when expected set is empty."""
        assert precision({1, 2, 3}, set()) == 0.0

    def test_precision_perfect_match(self):
        """Test precision with perfect match."""
        assert precision({1, 2, 3}, {1, 2, 3}) == 1.0

    def test_precision_partial_match(self):
        """Test precision with partial match."""
        assert precision({1, 2, 3, 4}, {1, 2, 5, 6}) == 0.5

    def test_precision_no_match(self):
        """Test precision with no correct predictions."""
        assert precision({1, 2, 3}, {4, 5, 6}) == 0.0


class TestRecall:
    """Tests for _recall function."""

    def test_recall_empty_predicted(self):
        """Test recall when no predictions are made."""
        assert recall(set(), {1, 2, 3}) == 0.0

    def test_recall_empty_expected(self):
        """Test recall when expected set is empty."""
        assert recall({1, 2, 3}, set()) == 0.0

    def test_recall_perfect_match(self):
        """Test recall with perfect match."""
        assert recall({1, 2, 3}, {1, 2, 3}) == 1.0

    def test_recall_partial_match(self):
        """Test recall with partial match."""
        assert recall({1, 2, 3, 4}, {1, 2, 5, 6}) == 0.5

    def test_recall_no_match(self):
        """Test recall with no correct predictions."""
        assert recall({1, 2, 3}, {4, 5, 6}) == 0.0


class TestF1Score:
    """Tests for _f1_score function."""

    def test_f1_empty_sets(self):
        """Test F1 score with empty sets."""
        assert f1_score(set(), set()) == 0.0

    def test_f1_perfect_match(self):
        """Test F1 score with perfect match."""
        assert f1_score({1, 2, 3}, {1, 2, 3}) == 1.0

    def test_f1_no_match(self):
        """Test F1 score with no match."""
        assert f1_score({1, 2, 3}, {4, 5, 6}) == 0.0

    def test_f1_partial_match(self):
        """Test F1 score with partial match."""
        assert f1_score({1, 2, 3, 4}, {1, 2, 5, 6}) == 0.5

    def test_f1_asymmetric_match(self):
        """Test F1 score with asymmetric precision/recall."""
        f1 = f1_score({1, 2}, {1, 2, 3, 4})
        assert abs(f1 - 0.667) < 0.01


class TestSimpleEval:
    """Tests for simple_eval function."""

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_simple_eval_perfect_predictions(self, mock_pages, mock_groups, mock_users):
        """Test simple_eval with perfect predictions."""
        mock_users.return_value = [{"id": 1}, {"id": 2}]
        mock_groups.return_value = [{"id": 10}]
        mock_pages.return_value = [{"id": 100}]

        test_data = {
            "users": [1, 2],
            "groups": [10],
            "pages": [100],
        }

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=10)

        assert result["users_precision"] == 1.0
        assert result["users_recall"] == 1.0
        assert result["users_f1"] == 1.0
        assert result["groups_precision"] == 1.0
        assert result["groups_recall"] == 1.0
        assert result["groups_f1"] == 1.0
        assert result["pages_precision"] == 1.0
        assert result["pages_recall"] == 1.0
        assert result["pages_f1"] == 1.0

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_simple_eval_partial_predictions(self, mock_pages, mock_groups, mock_users):
        """Test simple_eval with partial correct predictions."""
        mock_users.return_value = [{"id": 1}, {"id": 2}, {"id": 999}]
        mock_groups.return_value = [{"id": 10}, {"id": 20}]
        mock_pages.return_value = [{"id": 100}, {"id": 200}]

        test_data = {
            "users": [1, 2],
            "groups": [10],
            "pages": [100, 200],
        }

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=10)

        assert result["users_precision"] == 2 / 3
        assert result["users_recall"] == 1.0
        assert result["groups_precision"] == 0.5
        assert result["groups_recall"] == 1.0
        assert result["pages_precision"] == 1.0
        assert result["pages_recall"] == 1.0

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_simple_eval_no_predictions(self, mock_pages, mock_groups, mock_users):
        """Test simple_eval with empty recommendations."""
        mock_users.return_value = []
        mock_groups.return_value = []
        mock_pages.return_value = []

        test_data = {
            "users": [1, 2],
            "groups": [10],
            "pages": [100],
        }

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=10)

        assert result["users_precision"] == 0.0
        assert result["users_recall"] == 0.0
        assert result["users_f1"] == 0.0
        assert result["groups_precision"] == 0.0
        assert result["groups_recall"] == 0.0
        assert result["pages_f1"] == 0.0

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_simple_eval_empty_test_data(self, mock_pages, mock_groups, mock_users):
        """Test simple_eval with empty expected data."""
        mock_users.return_value = [{"id": 1}]
        mock_groups.return_value = [{"id": 10}]
        mock_pages.return_value = [{"id": 100}]

        test_data = {
            "users": [],
            "groups": [],
            "pages": [],
        }

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=10)

        assert result["users_precision"] == 0.0
        assert result["groups_precision"] == 0.0
        assert result["pages_precision"] == 0.0

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_simple_eval_with_top_k(self, mock_pages, mock_groups, mock_users):
        """Test simple_eval respects top_k parameter."""
        mock_users.return_value = [{"id": 1}, {"id": 2}]
        mock_groups.return_value = [{"id": 10}]
        mock_pages.return_value = [{"id": 100}]

        test_data = {
            "users": [1, 2],
            "groups": [10],
            "pages": [100],
        }

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=5)

        assert isinstance(result, dict)
        assert "users_precision" in result
        assert "groups_precision" in result
        assert "pages_precision" in result

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_simple_eval_missing_types_in_test_data(self, mock_pages, mock_groups, mock_users):
        """Test simple_eval when test_data doesn't have all keys."""
        mock_users.return_value = [{"id": 1}]
        mock_groups.return_value = [{"id": 10}]
        mock_pages.return_value = []

        test_data = {
            "users": [1],
            "groups": [10],}

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=10)

        assert result["users_precision"] == 1.0
        assert result["groups_precision"] == 1.0
        assert result["pages_precision"] == 0.0
        assert result["pages_recall"] == 0.0


class TestSimpleEvalIntegration:
    """Integration tests for simple_eval."""

    @patch('src.recommendation.prediction.simple.recommend_users_1hop')
    @patch('src.recommendation.prediction.simple.recommend_groups_1hop')
    @patch('src.recommendation.prediction.simple.recommend_pages_1hop')
    def test_all_metrics_are_between_0_and_1(self, mock_pages, mock_groups, mock_users):
        """Verify all metrics are valid probabilities."""
        mock_users.return_value = [{"id": i} for i in range(1, 6)]
        mock_groups.return_value = [{"id": i} for i in range(10, 15)]
        mock_pages.return_value = [{"id": i} for i in range(100, 103)]

        test_data = {
            "users": [1, 2, 3],
            "groups": [10, 11, 12],
            "pages": [100, 101],
        }

        result = simple_eval(MagicMock(), user_id=1, test_data=test_data, top_k=10)

        for metric_name, metric_value in result.items():
            assert 0.0 <= metric_value <= 1.0, f"{metric_name} = {metric_value} is out of range"
