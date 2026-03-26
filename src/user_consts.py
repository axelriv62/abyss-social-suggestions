import os
from py2neo import Graph

# Source directory of the project
PROJECT_PATH = "../.."

# Input directory
IN_FOLDER = os.path.join(PROJECT_PATH, "in")

# MongoDB connection details
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/?replicaSet=rs0"
)
MONGO_DB = os.getenv("MONGO_DB", "databases-recommendations")

# Neo4j connection details
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4jadmin")

# Initialize the Neo4j graph connection using py2neo.
graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

# Dataset sizes for random data generation.
NB_USERS = 30
NB_GROUPS = 8
NB_PAGES = 8
NB_POSTS = 50
NB_COMMENTS = 50