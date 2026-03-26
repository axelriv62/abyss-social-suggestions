from fastapi import FastAPI, HTTPException
import json

from src.chatbot.server.rag_query import QueryInput
from src.chatbot.langchain.components.agent import post_agent_executor
from src.chatbot.langchain.tests.async_utils import async_retry


app = FastAPI(title="Abyss Chatbot")


@async_retry(max_retries=3, delay=1)
async def invoke_agent_with_retry(query: str):
    return await post_agent_executor.ainvoke({"input": query})


@app.get("/")
async def get_status():
    return {"status": "running"}


@app.post("/agent")
async def ask_post_agent(query: QueryInput):
    """Ask the agent a question about posts, comments, or recommendations"""
    try:
        if not query.text or not query.text.strip():
            raise HTTPException(status_code=400, detail="Query text cannot be empty")

        print(f"DEBUG: Processing query: {query.text}")
        query_response = await invoke_agent_with_retry(query.text)
        print(f"DEBUG: Agent response keys: {query_response.keys()}")
        print(f"DEBUG: Agent output: {query_response.get('output')}")

        # Format intermediate steps as strings for serialization
        intermediate_steps = []
        for step in query_response.get("intermediate_steps", []):
            if isinstance(step, tuple) and len(step) >= 2:
                # step is (AgentAction, tool_output)
                tool_output = step[1]
                if isinstance(tool_output, str):
                    intermediate_steps.append(tool_output)
                else:
                    try:
                        intermediate_steps.append(json.dumps(tool_output))
                    except:
                        intermediate_steps.append(str(tool_output))
            elif isinstance(step, str):
                intermediate_steps.append(step)
            else:
                try:
                    intermediate_steps.append(json.dumps(step))
                except:
                    intermediate_steps.append(str(step))

        return {
            "input": query.text,
            "output": query_response.get("output", "No response from agent"),
            "intermediate_steps": intermediate_steps
        }
    except Exception as e:
        import traceback
        print(f"ERROR in /agent endpoint: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
