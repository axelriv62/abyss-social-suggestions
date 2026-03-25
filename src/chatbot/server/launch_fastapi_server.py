from fastapi import FastAPI
from src.chatbot.langchain.components.agent import post_agent_executor
from src.chatbot.server.post_query import PostQueryInput, PostQueryOutput
from src.chatbot.langchain.tests.async_utils import async_retry

app = FastAPI(title="Abyss Chatbot")

@async_retry(max_retries=3, delay=1)
async def invoke_agent_with_retry(query: str):
    return await post_agent_executor.ainvoke({"input": query})

@app.get("/")
async def get_status():
    return {"status": "running"}

@app.post("/agent")
async def ask_post_agent(query: PostQueryInput) -> PostQueryOutput:
    print(query.text)
    query_response = await invoke_agent_with_retry(query.text)
    query_response["intermediate_steps"] = [
        str(s) for s in query_response["intermediate_steps"]
    ]
    return query_response
