import requests
import json
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
import src.user_consts as consts

API_URL = "http://localhost:8001"
chat_model = ChatOllama(model=consts.OLLAMA_MODEL, base_url=consts.OLLAMA_BASE_URL, temperature=0)

PARSE_TEMPLATE = """Extract parameters from this recommendation query:

Query: {query}

Return JSON with:
- user_id (int, required)
- recommendation_type (str: "users", "groups", or "pages", required)
- hop_type (str: "1hop" or "khop", default "1hop")
- k_hop (int, default 2, only if khop)
- top_k (int, default 10)

Return ONLY valid JSON, no extra text.
Example: {{"user_id": 42, "recommendation_type": "users", "hop_type": "1hop", "top_k": 10}}
"""


def call_recommendation_api(
        recommendation_type: str,
        user_id: int,
        hop_type: str = "1hop",
        k_hop: int = 2,
        top_k: int = 10
) -> dict:
    """Call the structured recommendation API."""
    try:
        if hop_type == "1hop":
            endpoint = f"/recommend/{recommendation_type}/1hop/{user_id}"
            params = {"top_k": top_k}
        else:
            endpoint = f"/recommend/{recommendation_type}/khop/{user_id}"
            params = {"k_hop": k_hop, "top_k": top_k}

        response = requests.get(f"{API_URL}{endpoint}", params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"API call failed: {str(e)}"}


def parse_recommendation_query(query: str) -> dict:
    """Use LLM to parse natural language query into API parameters."""
    prompt = PromptTemplate(template=PARSE_TEMPLATE, input_variables=["query"])

    try:
        response = chat_model.invoke(prompt.format(query=query))
        params = json.loads(response.content)
        return params
    except Exception as e:
        print(f"Parsing error: {e}")
        return None


def recommend_via_api(query: str) -> dict:
    """Main entry point: parse query and call API."""
    parsed = parse_recommendation_query(query)

    if not parsed:
        return {"error": "Could not parse recommendation query"}

    result = call_recommendation_api(**parsed)
    return result
