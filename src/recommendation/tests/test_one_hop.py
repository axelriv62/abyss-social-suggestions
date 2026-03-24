import pytest
from unittest.mock import MagicMock
from src.recommendation.one_hop import (
    recommend_users_1hop,
    recommend_groups_1hop,
    recommend_pages_1hop,
)


@pytest.fixture
def mock_driver():
    """Create a mock Neo4j driver with context manager support."""
    driver = MagicMock()
    mock_session = MagicMock()
    driver.session.return_value.__enter__.return_value = mock_session
    driver.session.return_value.__exit__.return_value = None
    return driver, mock_session


def test_recommend_users_1hop_empty_result(mock_driver):
    """Test when no recommendations are found."""
    driver, mock_session = mock_driver
    mock_session.run.return_value = []

    result = recommend_users_1hop(driver, user_id=1, top_k=10)

    assert result == []
    mock_session.run.assert_called_once()


def test_recommend_users_1hop_with_results(mock_driver):
    """Test with mock results."""
    driver, mock_session = mock_driver
    mock_records = [
        {"id": 5, "score": 7, "mutual_friends": 6, "common_groups": 2, "common_pages": 1},
        {"id": 3, "score": 6, "mutual_friends": 0, "common_groups": 1, "common_pages": 1},
        {"id": 2, "score": 5, "mutual_friends": 1, "common_groups": 1, "common_pages": 0},
        {"id": 4, "score": 2, "mutual_friends": 0, "common_groups": 0, "common_pages": 2},
    ]
    mock_session.run.return_value = mock_records

    result = recommend_users_1hop(driver, user_id=1, top_k=10)

    print("RESULTATS",result)
    assert len(result) == 4
    assert result[0]["id"] == 5
    assert result[1]["id"] == 3
    assert result[2]["id"] == 2
    assert result[3]["id"] == 4


def test_recommend_users_1hop_top_k_limit(mock_driver):
    """Test that top_k limit is respected."""
    driver, mock_session = mock_driver
    mock_records = [{"id": i, "score": 5 - i} for i in range(2, 5)]  # Only 3 records
    mock_session.run.return_value = mock_records

    result = recommend_users_1hop(driver, user_id=1, top_k=3)

    assert len(result) == 3


def test_recommend_users_1hop_zero_top_k(mock_driver):
    """Test with top_k=0."""
    driver, _ = mock_driver
    result = recommend_users_1hop(driver, user_id=1, top_k=0)
    assert result == []


def test_recommend_groups_1hop_with_results(mock_driver):
    """Test group recommendations."""
    driver, mock_session = mock_driver
    mock_records = [
        {"id": 101, "score": 9, "friends_in_group": 3},
        {"id": 102, "score": 3, "friends_in_group": 1},
    ]
    mock_session.run.return_value = mock_records

    result = recommend_groups_1hop(driver, user_id=1, top_k=10)

    assert len(result) == 2
    assert result[0]["id"] == 101


def test_recommend_pages_1hop_with_results(mock_driver):
    """Test page recommendations."""
    driver, mock_session = mock_driver
    mock_records = [
        {"id": 201, "score": 6, "friends_follow_page": 2},
    ]
    mock_session.run.return_value = mock_records

    result = recommend_pages_1hop(driver, user_id=1, top_k=10)

    assert len(result) == 1
    assert result[0]["id"] == 201
