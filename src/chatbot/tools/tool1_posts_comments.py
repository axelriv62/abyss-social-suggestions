"""
Tool 1: Posts and Comments Summary
Tool for retrieving, summarizing posts and their comments.
This module provides functions to fetch posts, their comments, and generate summaries using an LLM.
"""

import src.user_consts as consts
from src.mongo.utils.comments import get_comments_by_post
from src.mongo.utils.posts import get_post_by_id
from src.mongo.utils.users import get_user_by_id

from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
import json

# Initialize LLM for summarization
chat_model = ChatOllama(
    model=consts.OLLAMA_MODEL,
    base_url=consts.OLLAMA_BASE_URL,
    temperature=0
)

# Summarization prompt template
SUMMARIZE_TEMPLATE = """Resume le contenu d'un post et de ses commentaires. 
Fournis une synthèse claire et concise du post ainsi que des principaux points discutés dans les commentaires.

CONTENU DU POST:
{post_content}

COMMENTAIRES:
{comments_text}

Fournis:
1. Une brève synthèse du post (2-3 phrases)
2. Les principaux thèmes discutés dans les commentaires (points clés)
3. Le sentiment global des commentaires (positif/négatif/mixte)
4. N'hallucine pas, base-toi uniquement sur le contenu fourni.
5. S'il n'y a pas de commentaires, indique "Pas de commentaires".

Résumé:"""


def get_post_with_comments(post_id: str) -> str:
    """
    Get a specific post and all its comments in a readable format.
    :param post_id: The MongoDB ObjectId of the post (string).
    :return: A JSON string containing the post content and its comments (string).
    """
    try:
        # Get the post
        post = get_post_by_id(post_id)
        if not post:
            return json.dumps({"error": f"Post with ID {post_id} not found"})

        # Get the post author info
        author = get_user_by_id(post.get("userId"))
        author_name = author.get("username", "Unknown") if author else "Unknown"

        # Get all comments for this post
        comments = get_comments_by_post(post_id)
        print("comments raw:", comments)
        for comment in comments:
            # Add author name to comment
            comment_author = get_user_by_id(comment.get("userId"))
            comment["author"] = comment_author.get("username", "Unknown")

            # Remove postId and userId
            comment.pop("_id", None)
            comment.pop("postId", None)
            comment.pop("userId", None)
        print("comments formatted:", comments)

        # Format the response
        result = {
            "post": {
                "content": post.get("content", ""),
                "author": author_name
            },
            "comments": comments
        }

        print("get_post_with_comments :", result)

        return json.dumps(result)

    except Exception as e:
        return json.dumps({"error": f"Error fetching post and comments: {str(e)}"})


def summarize_post_and_comments(post_id: str) -> str:
    """
    Get a post, its comments, and generate an AI-powered summary.
    :param: post_id: The MongoDB ObjectId of the post (string).
    :return: A JSON string containing the post, comments, and summary (string).
    """
    try:
        # Get the post and comments
        post_comments_json = get_post_with_comments(post_id)
        post_comments_data = json.loads(post_comments_json)

        if "error" in post_comments_data:
            return post_comments_json

        # Extract post and comments information
        post = post_comments_data["post"]
        comments = post_comments_data["comments"]

        # Format comments for summarization
        comments_text = ""
        if comments:
            for i, comment in enumerate(comments, 1):
                comments_text += f"{i}. {comment['author']}: {comment['content']}\n"
        else:
            comments_text = "No comments yet."

        # Generate summary using LLM
        prompt = PromptTemplate(
            template=SUMMARIZE_TEMPLATE,
            input_variables=["post_content", "comments_text"]
        )

        summary_response = chat_model.invoke(
            prompt.format(
                post_content=post["content"],
                comments_text=comments_text
            )
        )

        summary = summary_response.content.strip()

        # Return comprehensive result
        result = {
            "post": post,
            "comments": comments,
            "summary": summary,
            "comment_count": len(comments)
        }

        return json.dumps(result)

    except Exception as e:
        return json.dumps({"error": f"Error summarizing post: {str(e)}"})
