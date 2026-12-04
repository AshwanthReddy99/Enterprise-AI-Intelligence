
import os

from dotenv import load_dotenv
from pymongo import MongoClient


# Load environment variables
load_dotenv()

# Read MongoDB connection URL
MONGODB_URL = os.getenv("MONGODB_URL")

if not MONGODB_URL:
    raise ValueError("MONGODB_URL is missing in the .env file")


# Connect to MongoDB
client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000
)

# Select database
database = client["EnterpriseAI"]

# Select collection
documents_collection = database["documents"]


# Check database connection
def check_database_connection():

    client.admin.command("ping")

    return "MongoDB connected successfully"
