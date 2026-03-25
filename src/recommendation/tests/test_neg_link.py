import pytest
from unittest.mock import MagicMock, patch
from src.recommendation.neg_link import (
    recommend_users,
    recommend_groups,
    recommend_pages,
)

@pytest.fixture
def mock_graph():
    """
    Fixture to mock the Neo4j graph object where it is USED.
    We patch the graph object inside the neg_link module.
    """
    
    with patch('src.recommendation.neg_link.graph') as mocked_graph:
        yield mocked_graph

def test_recommend_users_with_results(mock_graph):
    """Test user recommendations with mock records."""
    mock_records = [
        {"user_id": "u2", "username": "alice", "score": 15},
        {"user_id": "u3", "username": "bob", "score": 8},
        {"user_id": "u4", "username": "charlie", "score": 3}
    ]

    mock_graph.run.return_value.data.return_value = mock_records

    result = recommend_users("u1", limit=10)

    assert len(result) == 3
    assert result[0]["user_id"] == "u2"
    assert result[0]["score"] == 15

def test_recommend_users_empty(mock_graph):
    """Test when no results are returned."""
    mock_graph.run.return_value.data.return_value = []
    result = recommend_users("u1", limit=5)
    assert result == []

def test_recommend_groups_scoring(mock_graph):
    """Test group scoring mapping."""
    mock_records = [
        {"group_id": "g1", "name": "Gaming", "score": 25},
        {"group_id": "g2", "name": "Tech", "score": 12}
    ]
    mock_graph.run.return_value.data.return_value = mock_records

    result = recommend_groups("u1", limit=2)

    assert len(result) == 2
    assert result[0]["name"] == "Gaming"

def test_recommend_pages_limit(mock_graph):
    """Test that the limit parameter is passed to the query."""
    mock_graph.run.return_value.data.return_value = [{"page_id": "p1", "name": "News", "score": 5}]

    limit_value = 3
    recommend_pages("u1", limit=limit_value)

    assert mock_graph.run.called
    _, kwargs = mock_graph.run.call_args
    assert kwargs["limit"] == limit_value

def test_recommendation_filtering_logic(mock_graph):
    """Test handling of single result."""
    mock_records = [{"user_id": "u99", "username": "ghost", "score": 0}]
    mock_graph.run.return_value.data.return_value = mock_records

    result = recommend_users("u1")

    assert len(result) == 1
    assert result[0]["score"] == 0