import json
import re
import src.user_consts as consts
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
import src.chatbot.tools.tool5_recommendation_api as api_tool
import src.chatbot.tools.tool1_posts_comments as posts_tool

agent_chat_model = ChatOllama(
    model=consts.OLLAMA_MODEL,
    base_url=consts.OLLAMA_BASE_URL,
    temperature=0
)

def extract_user_id(user_id_input):
    """Extract integer from user_id strings like 'u2', 'user2', '2', etc."""
    if isinstance(user_id_input, int):
        return user_id_input
    user_id_str = str(user_id_input).strip()
    match = re.search(r'\d+', user_id_str)
    if match:
        return int(match.group())
    raise ValueError(f"Could not extract user ID from: {user_id_input}")

@tool
def get_post_comments(post_id: int) -> str:
    """Get all comments on a specific post by post_id"""
    result = posts_tool.get_post_comments(post_id=post_id)
    return json.dumps(result) if isinstance(result, dict) else str(result)

@tool
def recommend_posts_wrapper(user_id: str, top_k: int = 3) -> str:
    """Recommend posts to a user. Accepts user_id as 'u2', 'user 2', or '2'"""
    try:
        user_id_int = extract_user_id(user_id)
        result = posts_tool.recommend_posts(user_id=user_id_int, top_k=top_k)
        return json.dumps(result) if isinstance(result, dict) else str(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def recommend_via_api(query: str) -> str:
    """Get recommendations for users, groups, or pages via API"""
    result = api_tool.recommend_via_api(query)
    return json.dumps(result) if isinstance(result, dict) else str(result)

agent_tools = [
    get_post_comments,
    recommend_posts_wrapper,
    recommend_via_api,
]

agent_prompt = ChatPromptTemplate.from_messages([
    ("system", """Tu es un assistant utile pour résumer des commentaires et faire des recommandations.

OUTILS DISPONIBLES :
- get_post_comments(post_id: int) → Récupère les commentaires d'un post
- recommend_posts_wrapper(user_id: str ou int, top_k: int) → Recommande des posts à un utilisateur
- recommend_via_api(query: str) → Recommande via l'API

RÈGLES STRICTES :
1. Pour "commentaires du post X" → get_post_comments(post_id=X)
2. Pour "recommandations pour user X" ou "user uX" → recommend_posts_wrapper(user_id=X, top_k=3)
3. Résume UNIQUEMENT les données retournées par l'outil
4. Accepte user_id au format 'u2', 'user 2', '2', etc.

Utilise TOUJOURS les outils en premier, jamais sans les appeler.
"""),
    ("user", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

post_agent_executor = create_react_agent(
    model=agent_chat_model,
    tools=agent_tools,
    prompt=agent_prompt,
)
