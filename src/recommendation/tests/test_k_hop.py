import pytest
from unittest.mock import MagicMock
from src.recommendation.k_hop import (
    recommend_users_khop,
    recommend_groups_khop,
    recommend_pages_khop,
)


@pytest.fixture
def mock_driver():
    """Create a mock Neo4j driver with context manager support."""
    driver = MagicMock()
    mock_session = MagicMock()
    driver.session.return_value.__enter__.return_value = mock_session
    driver.session.return_value.__exit__.return_value = None
    return driver, mock_session


def test_recommend_users_khop_empty_result(mock_driver):
    """Test when no user recommendations are found."""
    driver, mock_session = mock_driver
    mock_session.run.return_value = []

    result = recommend_users_khop(driver, user_id=1, k_hop=2, top_k=10)

    assert result == []
    mock_session.run.assert_called_once()


def test_recommend_users_khop_with_results(mock_driver):
    """Test user recommendations with mock results."""
    driver, mock_session = mock_driver
    mock_records = [
        {
            "id": 5,
            "my_friends": [10, 11, 12],
            "other_friends": [10, 11, 12],
            "my_groups": [1, 2],
            "other_groups": [1, 2],
            "my_pages": [100, 101],
            "other_pages": [100, 101]
        },
        {
            "id": 3,
            "my_friends": [10, 11, 12],
            "other_friends": [10, 11],
            "my_groups": [1, 2],
            "other_groups": [1],
            "my_pages": [100, 101],
            "other_pages": [100]
        },
        {
            "id": 2,
            "my_friends": [10, 11, 12],
            "other_friends": [10],
            "my_groups": [1, 2],
            "other_groups": [1],
            "my_pages": [100, 101],
            "other_pages": [100]
        },
    ]
    mock_session.run.return_value = mock_records

    result = recommend_users_khop(driver, user_id=1, k_hop=2, top_k=10)

    assert len(result) == 3
    assert result[0]["id"] == 5
    assert result[1]["id"] == 3
    assert result[2]["id"] == 2
    assert all("score" in r for r in result)


def test_recommend_users_khop_top_k_limit(mock_driver):
    """Test that top_k limit is respected for user recommendations."""
    driver, mock_session = mock_driver
    mock_records = [
        {
            "id": i,
            "my_friends": [10, 11],
            "other_friends": [10, 11],
            "my_groups": [1],
            "other_groups": [1],
            "my_pages": [100],
            "other_pages": [100]
        }
        for i in range(2, 5)
    ]
    mock_session.run.return_value = mock_records

    result = recommend_users_khop(driver, user_id=1, k_hop=2, top_k=2)

    assert len(result) == 2


def test_recommend_users_khop_zero_top_k(mock_driver):
    """Test user recommendations with top_k=0."""
    driver, _ = mock_driver

    result = recommend_users_khop(driver, user_id=1, k_hop=2, top_k=0)

    assert result == []


def test_recommend_users_khop_zero_khop(mock_driver):
    """Test user recommendations with k_hop=0."""
    driver, _ = mock_driver

    result = recommend_users_khop(driver, user_id=1, k_hop=0, top_k=10)

    assert result == []


def test_recommend_groups_khop_with_results(mock_driver):
    """Test k-hop group recommendations."""
    driver, mock_session = mock_driver
    mock_records = [
        {
            "id": 101,
            "my_khop_users": [10, 11, 12],
            "group_members": [10, 11, 12, 13]
        },
        {
            "id": 102,
            "my_khop_users": [10, 11, 12],
            "group_members": [10]
        },
    ]
    mock_session.run.return_value = mock_records

    result = recommend_groups_khop(driver, user_id=1, k_hop=2, top_k=10)

    assert len(result) == 2
    assert result[0]["id"] == 101
    assert result[0]["score"] > result[1]["score"]


def test_recommend_groups_khop_empty_result(mock_driver):
    """Test when no group recommendations are found."""
    driver, mock_session = mock_driver
    mock_session.run.return_value = []

    result = recommend_groups_khop(driver, user_id=1, k_hop=2, top_k=10)

    assert result == []


def test_recommend_pages_khop_with_results(mock_driver):
    """Test k-hop page recommendations."""
    driver, mock_session = mock_driver
    mock_records = [
        {
            "id": 201,
            "my_khop_users": [10, 11, 12],
            "page_followers": [10, 11]
        },
    ]
    mock_session.run.return_value = mock_records

    result = recommend_pages_khop(driver, user_id=1, k_hop=2, top_k=10)

    assert len(result) == 1
    assert result[0]["id"] == 201
    assert "score" in result[0]


def test_recommend_pages_khop_empty_result(mock_driver):
    """Test when no page recommendations are found."""
    driver, mock_session = mock_driver
    mock_session.run.return_value = []

    result = recommend_pages_khop(driver, user_id=1, k_hop=2, top_k=10)

    assert result == []


def test_recommend_groups_khop_zero_top_k(mock_driver):
    """Test group recommendations with top_k=0."""
    driver, _ = mock_driver

    result = recommend_groups_khop(driver, user_id=1, k_hop=2, top_k=0)

    assert result == []


def test_recommend_pages_khop_zero_top_k(mock_driver):
    """Test page recommendations with top_k=0."""
    driver, _ = mock_driver

    result = recommend_pages_khop(driver, user_id=1, k_hop=2, top_k=0)

    assert result == []


def test_recommend_groups_khop_zero_khop(mock_driver):
    """Test group recommendations with k_hop=0."""
    driver, _ = mock_driver

    result = recommend_groups_khop(driver, user_id=1, k_hop=0, top_k=10)

    assert result == []


def test_recommend_pages_khop_zero_khop(mock_driver):
    """Test page recommendations with k_hop=0."""
    driver, _ = mock_driver

    result = recommend_pages_khop(driver, user_id=1, k_hop=0, top_k=10)

    assert result == []