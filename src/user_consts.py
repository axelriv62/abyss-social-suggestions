import os
from py2neo import Graph

# Get the absolute path to src directory
SRC_PATH = os.path.dirname(os.path.abspath(__file__))
PROJECT_PATH = os.path.dirname(SRC_PATH)

# Input directory
IN_FOLDER = os.path.join(PROJECT_PATH, "in")

# MongoDB connection details
MONGO_URI = "mongodb://localhost:27017/"
MONGO_DB = "databases-recommendations"

# Neo4j connection details
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "neo4jadmin"
NEO4J_USERNAME = "neo4j"

# Initialize the Neo4j graph connection using py2neo.
graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
# Ollama configuration
OLLAMA_MODEL = "llama3.2:1b"
OLLAMA_BASE_URL = "http://localhost:11434"

# Dataset sizes for random data generation
NB_USERS = 30
NB_GROUPS = 8
NB_PAGES = 8
NB_POSTS = 50
NB_COMMENTS = 50
