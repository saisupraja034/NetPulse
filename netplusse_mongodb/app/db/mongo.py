from pymongo import MongoClient

from app.config import MONGODB_URI


def create_mongo_client() -> MongoClient:
    return MongoClient(MONGODB_URI, serverSelectionTimeoutMS=3000)