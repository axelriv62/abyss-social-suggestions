import json

from langchain_classic.agents import AgentExecutor
from langchain_classic.agents.format_scratchpad import format_to_tool_messages
from langchain_classic.agents.output_parsers import ToolsAgentOutputParser

import src.user_consts as consts
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
import src.chatbot.tools.tool2_recommendations as recommendations_tool
import src.chatbot.tools.tool1_posts_comments as posts_tool

agent_chat_model = ChatOllama(
    model=consts.OLLAMA_MODEL,
    base_url=consts.OLLAMA_BASE_URL,
    temperature=0
)

@tool
def get_post_comments(post_id: int) -> str:
    """Get all comments on a specific post by post_id"""
    result = posts_tool.get_post_comments(post_id=post_id)
    return json.dumps(result) if isinstance(result, dict) else str(result)

@tool
def recommend_posts_wrapper(user_id: str, top_k: int = 3) -> str:
    """Recommend posts to a user. Accepts user_id as 'u2', 'user 2', or '2'"""
    try:
        result = posts_tool.recommend_posts(user_id=user_id, top_k=top_k)
        return json.dumps(result) if isinstance(result, dict) else str(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def get_recommandations(query: str) -> str:
    """
    Get recommendations for users, groups, or pages via natural language query.

    Query examples:
    - "Recommend users to bylel (top 10)"
    - "Show groups for alice"
    - "Get page recommendations for bob (top 5)"
    """
    try:
        params = recommendations_tool.parse_recommendation_query(query)

        if not params:
            return json.dumps({"error": "Could not parse recommendation query"})

        recommendation_type = params.get("recommendation_type", "users")
        username = params.get("username")  # Get username from params
        top_k = params.get("top_k", 10)

        if not username:
            return json.dumps({"error": "username is required in the query"})

        result = recommendations_tool.get_recommandations(
            recommendation_type=recommendation_type,
            username=username,
            top_k=top_k
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"Recommendation failed: {str(e)}"})


agent_tools = [
    # get_post_comments,
    # recommend_posts_wrapper,
    get_recommandations,
    # get_resumed_post_comments,
]

# System prompt for the agent
agent_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """Tu es un assistant utile pour résumer des commentaires et faire des recommandations.

            RÈGLES IMPORTANTES POUR LES RÉPONSES :
            1. Présente EXACTEMENT les résultats que tu reçois des outils
            2. Si les résultats sont vides, dis simplement "Aucune recommandation disponible" ou "Pas de résultats trouvés"
            3. NE JAMAIS INVENTER, CRÉER OU HALLUCINER de données
            4. NE PAS transformer les résultats vides en listes fictives
            5. Pour les listes : présente les informations clés de manière lisible
            6. Ne présente jamais JSON ou des structures techniques directement

            OUTILS DISPONIBLES :
            1. get_post_comments(post_id: int) → Récupère les commentaires d'un post spécifique
            2. recommend_posts_wrapper(user_id: str, top_k: int) → Recommande des posts à un utilisateur
            3. get_recommandations(query: str) → Recommande des utilisateurs, des groupes ou des pages

            RÈGLES D'UTILISATION :
            - Pour "commentaires du post X" → Utilise get_post_comments
            - Pour "recommandations de posts" → Utilise recommend_posts_wrapper
            - Pour "recommandations d'utilisateurs/groupes/pages" → Utilise get_recommandations
            - Utilise TOUJOURS les outils d'abord, jamais sans les appeler
            - Sois précis et littéral dans ta réponse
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

# Create the agent executor
post_agent_executor = AgentExecutor(
    agent=agent,
    tools=agent_tools,
    return_intermediate_steps=True,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=10,
)