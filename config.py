import os


class Config:
    # Used by Flask to sign session cookies (login sessions) and CSRF tokens.
    # In production (Render), set this as a real environment variable or let Render generate it.
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-to-a-random-secret-key")

    # Centralized persistent storage directory:
    # On Render with a Persistent Disk, set DATA_DIR=/data
    # Locally, falls back to instance/ in the project folder
    basedir = os.path.abspath(os.path.dirname(__file__))
    DATA_DIR = os.environ.get("DATA_DIR", os.path.join(basedir, "instance"))
    os.makedirs(DATA_DIR, exist_ok=True)

    # Subdirectories for uploads, attachments, and ChromaDB vector store
    UPLOAD_FOLDER = os.path.join(DATA_DIR, "uploads")
    ATTACHMENTS_FOLDER = os.path.join(DATA_DIR, "attachments")
    VECTOR_STORE_FOLDER = os.path.join(DATA_DIR, "vector_store")

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(ATTACHMENTS_FOLDER, exist_ok=True)
    os.makedirs(VECTOR_STORE_FOLDER, exist_ok=True)

    # Database configuration:
    # Render (and most hosts) provide a DATABASE_URL environment variable
    # automatically once you attach a PostgreSQL database.
    # Otherwise, falls back to SQLite located inside DATA_DIR so it persists on disk!
    _default_db = f"sqlite:///{os.path.join(DATA_DIR, 'chatbot.db')}"
    _database_url = os.environ.get("DATABASE_URL", _default_db)

    # Render's DATABASE_URL sometimes starts with "postgres://", but
    # SQLAlchemy 1.4+ requires "postgresql://"
    if _database_url.startswith("postgres://"):
        _database_url = _database_url.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_DATABASE_URI = _database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Cap on any single request body, allowing large documents (default 100MB)
    MAX_CONTENT_LENGTH_MB = int(os.environ.get("MAX_CONTENT_LENGTH_MB", "100"))
    MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH_MB * 1024 * 1024
