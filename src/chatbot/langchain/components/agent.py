import json

from langchain_classic.agents import AgentExecutor
from langchain_classic.agents.format_scratchpad import format_to_tool_messages
from langchain_classic.agents.output_parsers import ToolsAgentOutputParser
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool

import src.user_consts as consts
import src.chatbot.tools.tool2_recommendations as recommendations_tool
import src.chatbot.tools.tool1_posts_comments as posts_tool

agent_chat_model = ChatOllama(
    model=consts.OLLAMA_MODEL,
    base_url=consts.OLLAMA_BASE_URL,
    temperature=0
)


@tool
def get_post_comments(post_id: int) -> str:
    """Get all comments on a specific post by post_id.

    Args:
        post_id: The ID of the post to get comments for (e.g., 1, 2, 3)
    """
    try:
        result = posts_tool.get_post_comments(post_id=post_id)
        return json.dumps(result) if isinstance(result, dict) else str(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def recommend_posts_wrapper(user_id: str, top_k: int = 3) -> str:
    """Recommend posts to a user.

    Args:
        user_id: The username or user identifier (e.g., 'alice', 'bob', 'u2', '2')
        top_k: Number of post recommendations to return (default 3)
    """
    try:
        result = posts_tool.recommend_posts(user_id=user_id, top_k=top_k)
        return json.dumps(result) if isinstance(result, dict) else str(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def get_recommendations_for_users(username: str, top_k: int = 10) -> str:
    """Get user recommendations for a specific person.

    Args:
        username: The username to get recommendations for (e.g., 'axel', 'quentin', 'sophie')
        top_k: Number of recommendations to return (default 10)

    Example:
        - get_recommendations_for_users(username='axel', top_k=10)
        - get_recommendations_for_users(username='quentin')
    """
    try:
        result = recommendations_tool.get_recommandations(
            recommendation_type="users",
            username=username,
            top_k=top_k
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"User recommendation failed: {str(e)}"})


@tool
def get_recommendations_for_groups(username: str, top_k: int = 10) -> str:
    """Get group recommendations for a specific person.

    Args:
        username: The username to get recommendations for (e.g., 'axel', 'quentin', 'sophie')
        top_k: Number of recommendations to return (default 10)

    Example:
        - get_recommendations_for_groups(username='bylel', top_k=5)
        - get_recommendations_for_groups(username='lucas')
    """
    try:
        result = recommendations_tool.get_recommandations(
            recommendation_type="groups",
            username=username,
            top_k=top_k
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"Group recommendation failed: {str(e)}"})


@tool
def get_recommendations_for_pages(username: str, top_k: int = 10) -> str:
    """Get page recommendations for a specific person.

    Args:
        username: The username to get recommendations for (e.g., 'axel', 'quentin', 'sophie')
        top_k: Number of recommendations to return (default 10)

    Example:
        - get_recommendations_for_pages(username='sophie', top_k=5)
        - get_recommendations_for_pages(username='thomas')
    """
    try:
        result = recommendations_tool.get_recommandations(
            recommendation_type="pages",
            username=username,
            top_k=top_k
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"Page recommendation failed: {str(e)}"})


agent_tools = [
    get_post_comments,
    recommend_posts_wrapper,
    get_recommendations_for_users,
    get_recommendations_for_groups,
    get_recommendations_for_pages,
]

# System prompt for the agent
agent_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """Tu es un assistant utile pour récupérer des commentaires et faire des recommandations.

OUTILS DISPONIBLES:
1. get_post_comments(post_id) → Récupère les commentaires d'un post
2. recommend_posts_wrapper(user_id, top_k) → Recommande des posts à un utilisateur
3. get_recommendations_for_users(username, top_k) → Recommande des UTILISATEURS
4. get_recommendations_for_groups(username, top_k) → Recommande des GROUPES
5. get_recommendations_for_pages(username, top_k) → Recommande des PAGES

RÈGLES D'UTILISATION - Matche la requête utilisateur au bon tool:
IMPORTANT: Dans la requête utilisateur, cherche les mots clés:
- "pages" ou "page" → Utilise get_recommendations_for_pages
- "groupes" ou "groupe" → Utilise get_recommendations_for_groups
- "utilisateurs" ou "utilisateur" ou "user" → Utilise get_recommendations_for_users
- "posts" ou "post" → Utilise recommend_posts_wrapper
- "commentaires" ou "commentaire" → Utilise get_post_comments

EXEMPLES CONCRETS:
- "Donne moi les PAGES recommandées pour quentin" → get_recommendations_for_pages(username='quentin', top_k=10)
- "Donne moi les GROUPES recommandés pour quentin" → get_recommendations_for_groups(username='quentin', top_k=10)
- "Donne moi les recommandations d'UTILISATEURS pour quentin" → get_recommendations_for_users(username='quentin', top_k=10)
- "Recommande des posts pour quentin" → recommend_posts_wrapper(user_id='quentin', top_k=3)
- "Donne moi les commentaires du post 1" → get_post_comments(post_id=1)

RÈGLES IMPORTANTES:
1. Lis ATTENTIVEMENT et comprends exactement ce que demande l'utilisateur
2. Identifie le TYPE demandé (PAGES, GROUPES, UTILISATEURS, POSTS, COMMENTAIRES)
3. Extrais le USERNAME ou POST_ID de la requête
4. Appelle le tool CORRECT avec les bons paramètres
5. Présente EXACTEMENT les résultats reçus - NE PAS transformer ou halluciner
6. Si résultat vide, dis "Aucune recommandation disponible"
7. Sois littéral et précis
            """,
        ),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]
)

# Bind tools to the model
agent_llm_with_tools = agent_chat_model.bind_tools(agent_tools)

# Create the agent as a runnable chain
agent = (
    {
        "input": lambda x: x["input"],
        "agent_scratchpad": lambda x: format_to_tool_messages(
            x["intermediate_steps"]
        ),
    }
    | agent_prompt
    | agent_llm_with_tools
    | ToolsAgentOutputParser()
)

# Create the agent executor with timeout settings
post_agent_executor = AgentExecutor(
    agent=agent,
    tools=agent_tools,
    return_intermediate_steps=True,
    verbose=True,
)
