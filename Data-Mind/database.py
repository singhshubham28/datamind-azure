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


def insert_user(username, email, password):
    document = {"key": username, "email": email, "password": password}
    try:
        users_collection.insert_one(document)
        return document
    except DuplicateKeyError:
        return None


# insert_user("peter", "google@gmail.com", "peter123")


def fetch_all_users():
    return list(users_collection.find({}, {"_id": 0}))


# print(fetch_all_users())


def get_user(username):
    return users_collection.find_one({"key": username}, {"_id": 0})


# print(get_user("peter"))


def update_user(username, updates):
    users_collection.update_one({"key": username}, {"$set": updates})
    return get_user(username)


# update_user("peter", updates={"email": "peter@gmail.com"})


def delete_user(username):
    return users_collection.delete_one({"key": username})


# delete_user("peter")
