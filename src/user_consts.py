import os

# Source directory of the project
PROJECT_PATH = "../.."

# Input directory
IN_FOLDER = os.path.join(PROJECT_PATH, "in")

# MongoDB connection details
MONGO_URI = "mongodb://localhost:27017/"
MONGO_DB = "databases-recommendations"

# Neo4j connection details
NEO4J_URI = "bolt://localhost:7687"