import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError

load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI")
MONGODB_DB_NAME = os.environ.get("MONGODB_DB_NAME", "data_mind")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not set. Please configure it in your environment.")

client = MongoClient(MONGODB_URI)
db = client[MONGODB_DB_NAME]
users_collection = db["Users"]
users_collection.create_index("key", unique=True)


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using Flask-compatible password hashing."""
    from werkzeug.security import generate_password_hash
    return generate_password_hash(plain_password)


def insert_user(username, email, password):
    document = {"key": username, "email": email, "password": password}
    try:
        users_collection.insert_one(document)
        return document
    except DuplicateKeyError:
        return None


def fetch_users():
    """
    Returns all users as a list of dicts.
    Alias for fetch_all_users() — this name is what app.py imports.
    """
    return list(users_collection.find({}, {"_id": 0}))


# Keep the old name too so nothing else breaks
fetch_all_users = fetch_users


def get_user(username):
    return users_collection.find_one({"key": username}, {"_id": 0})


def update_user(username, updates):
    users_collection.update_one({"key": username}, {"$set": updates})
    return get_user(username)


def delete_user(username):
    return users_collection.delete_one({"key": username})