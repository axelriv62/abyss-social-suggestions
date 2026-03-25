import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))
import src.user_consts as consts
from pymongo import MongoClient
from langchain.tools import tool

# Connect to MongoDB
client = MongoClient(consts.MONGO_URI)
db = client[consts.MONGO_DB]


@tool
def get_post_comments(post_id: int) -> str:
    """Get all comments on a specific post from MongoDB."""
    try:
        comments_collection = db['Comments']
        # Convert post_id to "post{id}" format to match MongoDB
        post_query = f"post{post_id}"
        comments = list(comments_collection.find({'postId': post_query}))

        if not comments:
            return f"No comments found for post {post_id}"

        # Format comments in natural language
        result = f"Comments on post {post_id}:\n"
        for comment in comments:
            user_id = comment.get('userId', 'Unknown')
            text = comment.get('content', '')
            result += f"- User {user_id}: {text}\n"

        return result
    except Exception as e:
        return f"Error fetching comments: {str(e)}"


@tool
def recommend_posts(user_id: int, top_k: int = 3) -> str:
    """Recommend posts to a user based on MongoDB data."""
    try:
        posts_collection = db['Posts']
        posts = list(posts_collection.find().limit(top_k))

        if not posts:
            return "No posts found to recommend"

        result = f"Recommended posts for user {user_id}:\n"
        for post in posts:
            post_id = post.get('_id', 'Unknown')
            text = post.get('content', '')[:100]
            result += f"- Post {post_id}: {text}...\n"

        return result
    except Exception as e:
        return f"Error fetching recommendations: {str(e)}"
