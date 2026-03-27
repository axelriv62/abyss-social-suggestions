"""
Tool 2: Recommendations
This tool generates recommendations for users, groups, or pages based on a natural language query.
It uses pattern matching to parse the query and extract parameters such as username, recommendation type, and top_k.
The tool then retrieves the user ID from the database and calls the appropriate recommendation function to get the recommendations.
The response is returned in a structured format containing the recommendations or an error message if any issues arise.
"""
import src.user_consts as consts
from src.mongo.utils.users import get_user_by_username
from src.recommendation.union import recommend_users_union, recommend_groups_union, recommend_pages_union

from bson import ObjectId
import re

def convert_objectid_to_str(obj):
    """
    Recursively convert ObjectId objects to strings in dictionaries and lists.
    This allows MongoDB documents to be JSON serializable.
    """
    if isinstance(obj, ObjectId):
        return str(obj)
    elif isinstance(obj, dict):
        return {key: convert_objectid_to_str(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_objectid_to_str(item) for item in obj]
    else:
        return obj


def clean_username(username: str) -> str:
    """
    Clean username by removing common French stop words and extra text.
    Examples:
    - "utilisateurs de Axel" -> "axel"
    - "de lucas" -> "lucas"
    - "pour quentin" -> "quentin"
    """
    stop_words = ["de", "pour", "du", "la", "le", "utilisateurs", "utilisateur", "groupes", "groupe", "pages", "page", "to", "for"]

    words = username.lower().split()
    cleaned_words = [w for w in words if w not in stop_words and w.strip()]

    if cleaned_words:
        return cleaned_words[0]  # Return first meaningful word

    return username.strip().lower()


def parse_recommendation_query(query: str) -> dict:
    """
    Parse natural language query using pattern matching (not LLM).
    Robust approach that works even if LLM is unavailable.

    Supports patterns like:
    - "Recommend users to bylel"
    - "donne moi les recommandations d'utilisateurs pour quentin"
    - "recommend 5 groups for sophie"
    - "pages pour lucas"
    """
    query_lower = query.lower()

    # Determine recommendation type
    recommendation_type = "users"  # default

    if "group" in query_lower or "groupe" in query_lower:
        recommendation_type = "groups"
    elif "page" in query_lower:
        recommendation_type = "pages"
    elif "user" in query_lower or "utilisateur" in query_lower:
        recommendation_type = "users"

    # Extract username - look for common patterns
    username = None

    # Pattern 1: "for <username>" or "pour <username>"
    match = re.search(r'(?:for|pour|à|au)\s+([a-zA-Z0-9_]+)', query_lower)
    if match:
        username = match.group(1)

    # Pattern 2: "to <username>"
    if not username:
        match = re.search(r'to\s+([a-zA-Z0-9_]+)', query_lower)
        if match:
            username = match.group(1)

    # Pattern 3: Last word (fallback)
    if not username:
        words = query.lower().split()
        # Take the last word that looks like a username
        for word in reversed(words):
            word_clean = re.sub(r'[^a-zA-Z0-9_]', '', word)
            if word_clean and len(word_clean) > 1:
                username = word_clean
                break

    if not username:
        return None

    # Clean username
    username = clean_username(username)

    # Extract top_k number
    top_k = 10  # default
    match = re.search(r'(\d+)', query)
    if match:
        potential_top_k = int(match.group(1))
        if 1 <= potential_top_k <= 100:  # Reasonable bounds
            top_k = potential_top_k

    return {
        "username": username,
        "recommendation_type": recommendation_type,
        "top_k": top_k
    }


def get_recommandations(recommendation_type: str, username: str, k_hop: int = 2, top_k: int = 10) -> dict:
    """
    Get recommendations for users, groups, or pages based on the specified recommendation type and username.
    :param recommendation_type: Type of recommendation ("users", "groups", or "pages").
    :param username: The username for whom to generate recommendations (string).
    :param k_hop: Number of hops for k-hop recommendations (default: 2). Only used if hop_type is "khop".
    :param top_k: Number of top recommendations to return (default: 10).
    :return: Dictionary containing the recommendations or an error message if the recommendation type is invalid.
    """
    try:
        # Clean username one more time as failsafe
        username = clean_username(username)

        # Get the user document from the username
        user_doc = get_user_by_username(username)
        if not user_doc:
            return {"error": f"User '{username}' not found"}

        # Extract the actual user ID from the document
        user_id = user_doc.get("_id") or user_doc.get("id")
        if not user_id:
            return {"error": f"Could not extract user ID for username '{username}'"}

        # Convert to string for Neo4j query
        user_id = str(user_id)

        # Get recommendations based on the specified type and user ID using the appropriate recommendation function
        if recommendation_type == "users":
            recommandations = recommend_users_union(graph=consts.graph, user_id=user_id, top_k=top_k)

        elif recommendation_type == "groups":
            recommandations = recommend_groups_union(graph=consts.graph, user_id=user_id, top_k=top_k)

        elif recommendation_type == "pages":
            recommandations = recommend_pages_union(graph=consts.graph, user_id=user_id, top_k=top_k)

        else:
            return {"error": f"Invalid recommendation type: {recommendation_type}"}

        return {"recommendations": recommandations}

    except Exception as e:
        return {"error": f"Failed to get recommendations: {str(e)}"}
