import os
import re
import secrets
import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)

# ── MongoDB ───────────────────────────────────────────────────────────────────
MONGODB_URI     = os.environ.get("MONGODB_URI")
MONGODB_DB_NAME = os.environ.get("MONGODB_DB_NAME", "data_mind")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not set. Please configure it in your environment.")

client           = MongoClient(MONGODB_URI)
db               = client[MONGODB_DB_NAME]
users_collection = db["Users"]
users_collection.create_index("key",      unique=True)
users_collection.create_index("username", unique=True)

# ── TTL index: auto-delete tokens older than 5 minutes ───────────────────────
db["auth_tokens"].create_index("created", expireAfterSeconds=300)


# ── Helpers ───────────────────────────────────────────────────────────────────

def hash_password(password):
    return generate_password_hash(password)


def check_password(plain, hashed):
    if check_password_hash(hashed, plain):
        return True

    try:
        import bcrypt
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def validate_email(email):
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))


def create_auth_token(username, name):
    """Generate a one-time token, store it in MongoDB, and return it."""
    token = secrets.token_urlsafe(32)
    db["auth_tokens"].insert_one({
        "token":    token,
        "username": username,
        "name":     name,
        "created":  datetime.datetime.utcnow()  # utcnow() required for MongoDB TTL index
    })
    return token


def _token_payload(token_document):
    if not token_document:
        return None

    user = users_collection.find_one({"username": token_document.get("username")}, {"_id": 0}) or {}
    return {
        "valid": True,
        "username": token_document.get("username"),
        "name": token_document.get("name") or user.get("name") or token_document.get("username"),
        "joined_date": user.get("date_joined", "2026"),
    }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("app.html")


@app.route("/feedback")
def feedback():
    return render_template("feedback.html")


# ── SIGN UP ───────────────────────────────────────────────────────────────────
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or {}

    name     = (data.get("name") or "").strip()
    email    = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "")

    if not name or not email or not password:
        return jsonify({"message": "All fields are required."}), 400

    if not validate_email(email):
        return jsonify({"message": "Invalid email address."}), 400

    if len(password) < 6:
        return jsonify({"message": "Password must be at least 6 characters."}), 400

    username = re.sub(r"[^a-zA-Z0-9]", "", name).lower()
    if len(username) < 2:
        username = "user" + username

    if users_collection.find_one({"key": email}):
        return jsonify({"message": "An account with this email already exists."}), 409

    base_username = username
    counter = 1
    while users_collection.find_one({"username": username}):
        username = base_username + str(counter)
        counter += 1

    hashed_password = hash_password(password)
    document = {
        "key":         email,
        "username":    username,
        "password":    hashed_password,
        "date_joined": str(datetime.datetime.now()),
    }

    try:
        users_collection.insert_one(document)
    except DuplicateKeyError:
        return jsonify({"message": "Email or username already exists."}), 409

    token = create_auth_token(username, name)

    return jsonify({
        "message":  "Account created successfully. Please sign in.",
    }), 201


# ── SIGN IN ───────────────────────────────────────────────────────────────────
@app.route("/api/signin", methods=["POST"])
def signin():
    data = request.get_json(silent=True) or {}

    email    = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "")

    if not email or not password:
        return jsonify({"message": "Please fill in all fields."}), 400

    user = users_collection.find_one({"key": email}, {"_id": 0})

    if not user:
        return jsonify({"message": "Invalid email or password."}), 401

    try:
        valid = check_password(password, user["password"])
    except Exception:
        valid = False

    if not valid:
        return jsonify({"message": "Invalid email or password."}), 401

    token = create_auth_token(
        username=user["username"],
        name=user.get("name", user["username"])
    )

    return jsonify({
        "message":  "Signed in successfully.",
        "redirect": f"http://127.0.0.1:8501/?token={token}"
    }), 200


@app.route("/api/validate-token", methods=["POST"])
def validate_token():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()

    if not token:
        return jsonify({"valid": False, "message": "Token is required."}), 400

    token_document = db["auth_tokens"].find_one({"token": token}, {"_id": 0})
    payload = _token_payload(token_document)
    if not payload:
        return jsonify({"valid": False, "message": "Invalid or expired token."}), 401

    return jsonify(payload), 200


@app.route("/api/logout", methods=["POST"])
def logout():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()

    if token:
        db["auth_tokens"].delete_many({"token": token})

    return jsonify({"message": "Logged out successfully."}), 200


# ── FORGOT PASSWORD ───────────────────────────────────────────────────────────
@app.route("/api/forgot-password", methods=["POST"])
def forgot_password():
    data  = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()

    if not email:
        return jsonify({"message": "Email is required."}), 400

    if not validate_email(email):
        return jsonify({"message": "Invalid email address."}), 400

    user = users_collection.find_one({"key": email})

    # Always return same message to prevent email enumeration attacks
    if not user:
        return jsonify({"message": "If that email exists, a reset link has been sent."}), 200

    # ── TODO: Send actual reset email here ──────────────────────────────────
    # Example using smtplib or SendGrid:
    #
    # import smtplib, secrets
    # from email.mime.text import MIMEText
    # token = secrets.token_urlsafe(32)
    # users_collection.update_one({"key": email}, {"$set": {"reset_token": token,
    #     "reset_expires": str(datetime.datetime.now() + datetime.timedelta(hours=1))}})
    # reset_link = f"http://127.0.0.1:5000/reset-password?token={token}"
    # msg = MIMEText(f"Click to reset your password: {reset_link}")
    # msg['Subject'] = 'Data Mind — Password Reset'
    # msg['From'] = 'noreply@datamind.com'
    # msg['To'] = email
    # with smtplib.SMTP('smtp.gmail.com', 587) as s:
    #     s.starttls()
    #     s.login(os.environ['SMTP_USER'], os.environ['SMTP_PASS'])
    #     s.send_message(msg)
    # ────────────────────────────────────────────────────────────────────────

    return jsonify({"message": "If that email exists, a reset link has been sent."}), 200


# ── RUN ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, port=5000)