import json
import re
from bson import ObjectId

from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
import src.user_consts as consts
from src.mongo.utils.groups import get_group_by_id
from src.mongo.utils.pages import get_page_by_id
from src.mongo.utils.users import get_user_by_id, get_user_by_username
from src.recommendation.one_hop import recommend_users_1hop, recommend_groups_1hop, recommend_pages_1hop

API_URL = "http://localhost:8001"
chat_model = ChatOllama(model=consts.OLLAMA_MODEL, base_url=consts.OLLAMA_BASE_URL, temperature=0)

PARSE_TEMPLATE = """Extract these parameters from the recommendation query and return ONLY a JSON object, nothing else.

Query: {query}

Extract:
- username: the username for whom to generate recommendations (string)
- recommendation_type: one of "users", "groups", or "pages"
- top_k: number of recommendations (default 10)

JSON format (return ONLY this):
{{"username": "...", "recommendation_type": "...", "top_k": 10}}
"""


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


def extract_json_from_response(response_text: str) -> dict:
    """
    Extract JSON from LLM response, handling cases where LLM adds extra text.
    Tries multiple approaches to extract valid JSON.
    """
    try:
        # Try direct parsing first
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass

    # Try to find JSON object in the response (handles markdown code blocks)
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text, re.DOTALL)
    if json_match:
        try:
            json_str = json_match.group(0)
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass

    # Try to find JSON array in the response
    json_array_match = re.search(r'\[.*\]', response_text, re.DOTALL)
    if json_array_match:
        try:
            json_str = json_array_match.group(0)
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass

    print(f"DEBUG: Could not extract JSON from: {response_text}")
    return None


def parse_recommendation_query(query: str) -> dict:
    """
    Use LLM to parse natural language query into API parameters.
    Handles JSON extraction from LLM response with error recovery.
    """
    prompt = PromptTemplate(template=PARSE_TEMPLATE, input_variables=["query"])

    try:
        response = chat_model.invoke(prompt.format(query=query))
        response_text = response.content.strip()

        print(f"LLM Response: {response_text}")  # Debug logging

        # Extract JSON from response (handles cases with extra text)
        params = extract_json_from_response(response_text)

        if not params:
            print(f"Failed to extract JSON from response: {response_text}")
            return None

        # Validate required fields - check for 'username' not 'user_id'
        if "username" not in params or "recommendation_type" not in params:
            print(f"Missing required fields in parsed params: {params}")
            return None

        # Ensure username is a string
        params["username"] = str(params["username"]).strip()

        # Set defaults
        if "top_k" not in params:
            params["top_k"] = 10
        else:
            params["top_k"] = int(params["top_k"])

        # Validate recommendation_type
        if params["recommendation_type"] not in ["users", "groups", "pages"]:
            print(f"Invalid recommendation_type: {params['recommendation_type']}")
            return None

        print(f"Successfully parsed params: {params}")  # Debug logging
        return params

    except Exception as e:
        print(f"Parsing error: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_recommandations(recommendation_type: str, username: str, k_hop: int = 2, top_k: int = 10) -> dict[
    str, list[dict]]:
    """
    Get recommendations for users, groups, or pages based on the specified recommendation type and username.
    :param recommendation_type: Type of recommendation ("users", "groups", or "pages").
    :param username: The username for whom to generate recommendations (string).
    :param k_hop: Number of hops for k-hop recommendations (default: 2). Only used if hop_type is "khop".
    :param top_k: Number of top recommendations to return (default: 10).
    :return: Dictionary containing the recommendations or an error message if the recommendation type is invalid.
    """
    try:
        print(f"DEBUG: Getting recommendations for username='{username}', type='{recommendation_type}', top_k={top_k}")

        # Get the user document from the username
        user_doc = get_user_by_username(username)

        if not user_doc:
            print(f"DEBUG: User '{username}' not found in database")
            return {"error": f"User '{username}' not found"}

        # Extract the actual user ID from the document
        user_id = user_doc.get("_id") or user_doc.get("id")

        if not user_id:
            print(f"DEBUG: Could not extract user ID from user document: {user_doc}")
            return {"error": f"Could not extract user ID for username '{username}'"}

        # Convert to string for Neo4j query
        user_id = str(user_id)
        print(f"DEBUG: Extracted user_id='{user_id}' for username='{username}'")

        # Get recommendations based on the specified type and user ID using the appropriate recommendation function
        if recommendation_type == "users":
            print(f"DEBUG: Calling recommend_users_1hop with user_id='{user_id}'")
            recommandations = recommend_users_1hop(graph=consts.graph, user_id=user_id, top_k=top_k)

        elif recommendation_type == "groups":
            print(f"DEBUG: Calling recommend_groups_1hop with user_id='{user_id}'")
            recommandations = recommend_groups_1hop(graph=consts.graph, user_id=user_id, top_k=top_k)

        elif recommendation_type == "pages":
            print(f"DEBUG: Calling recommend_pages_1hop with user_id='{user_id}'")
            recommandations = recommend_pages_1hop(graph=consts.graph, user_id=user_id, top_k=top_k)

        else:
            return {"error": f"Invalid recommendation type: {recommendation_type}"}

        print(f"DEBUG: Got {len(recommandations)} recommendations")

        # Get the IDs of the recommended items and fetch their full details from the database
        recommended_ids = [rec["id"] for rec in recommandations]
        result = []

        if recommendation_type == "users":
            for rec_user_id in recommended_ids:
                user_details = get_user_by_id(rec_user_id)
                if user_details:
                    # Convert ObjectId to string for JSON serialization
                    user_details = convert_objectid_to_str(user_details)
                    result.append(user_details)
                else:
                    print(f"DEBUG: Could not find user details for ID '{rec_user_id}'")

        elif recommendation_type == "groups":
            for group_id in recommended_ids:
                group_details = get_group_by_id(group_id)
                if group_details:
                    # Convert ObjectId to string for JSON serialization
                    group_details = convert_objectid_to_str(group_details)
                    result.append(group_details)
                else:
                    print(f"DEBUG: Could not find group details for ID '{group_id}'")

        elif recommendation_type == "pages":
            for page_id in recommended_ids:
                page_details = get_page_by_id(page_id)
                if page_details:
                    # Convert ObjectId to string for JSON serialization
                    page_details = convert_objectid_to_str(page_details)
                    result.append(page_details)
                else:
                    print(f"DEBUG: Could not find page details for ID '{page_id}'")

        print(f"DEBUG: Fetched details for {len(result)} items")
        return {"recommendations": result}

    except Exception as e:
        print(f"Error in get_recommandations: {e}")
        import traceback
        traceback.print_exc()
        return {"error": f"Failed to get recommendations: {str(e)}"}


def recommend_via_api(query: str) -> dict:
    """Main entry point: parse query and call the recommendation function."""
    parsed = parse_recommendation_query(query)

    if not parsed:
        return {"error": "Could not parse recommendation query"}

    result = get_recommandations(**parsed)
    return result
