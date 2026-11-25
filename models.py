from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    conversations = db.relationship(
        "Conversation", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    # NEW (RAG): every document a user uploads to their knowledge base.
    # Deleting a user cleans up their documents automatically.
    documents = db.relationship(
        "Document", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)


class Conversation(db.Model):
    """
    One row per chat thread - this is what shows up as one entry in the
    left sidebar, same as a "chat" in ChatGPT's UI.
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    # NEW: shown in the sidebar. Starts as None ("New chat") and gets set
    # automatically from the user's first message once they send one -
    # exactly like ChatGPT auto-names a chat after your first prompt.
    title = db.Column(db.String(60), nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    messages = db.relationship(
        "Message",
        backref="conversation",
        lazy=True,
        order_by="Message.created_at",
        cascade="all, delete-orphan",
    )


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey("conversation.id"), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    attachments = db.Column(db.Text, nullable=True)  # JSON-encoded list of {"filename": str, "url": str}
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


# ----------------------------------------------------------------------
# RAG: Document metadata
#
# A Document is one uploaded file (PDF / DOCX / TXT / MD) in a user's
# personal knowledge base. The actual chunk text + embeddings live in the
# Chroma vector database (see vector_store.py); this table just tracks
# which files exist so they can be listed / deleted, and so the vector
# store knows which chunks belong to which upload.
# ----------------------------------------------------------------------
class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Multimodal & Large-File tracking
    file_path = db.Column(db.String(500), nullable=True)
    file_size = db.Column(db.Integer, nullable=True, default=0)
    file_hash = db.Column(db.String(64), nullable=True)
    file_type = db.Column(db.String(50), nullable=True)
    page_count = db.Column(db.Integer, nullable=True, default=0)
    chunk_count = db.Column(db.Integer, nullable=True, default=0)
    status = db.Column(db.String(50), nullable=False, default="completed")
    status_message = db.Column(db.String(255), nullable=True, default="Completed")
    error_message = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else "",
            "file_size": self.file_size or 0,
            "file_type": self.file_type or "",
            "page_count": self.page_count or 0,
            "chunk_count": self.chunk_count or 0,
            "status": self.status or "completed",
            "status_message": self.status_message or "Completed",
            "error_message": self.error_message or None,
        }


def init_db_schema(app):
    """
    Non-destructive schema migration:
    Safely adds new columns to existing document tables without resetting data.
    """
    with app.app_context():
        db.create_all()
        try:
            with db.engine.connect() as conn:
                inspector = db.inspect(conn)
                existing_cols = {c["name"] for c in inspector.get_columns("document")}

                columns_to_add = [
                    ("file_path", "VARCHAR(500)"),
                    ("file_size", "INTEGER DEFAULT 0"),
                    ("file_hash", "VARCHAR(64)"),
                    ("file_type", "VARCHAR(50)"),
                    ("page_count", "INTEGER DEFAULT 0"),
                    ("chunk_count", "INTEGER DEFAULT 0"),
                    ("status", "VARCHAR(50) DEFAULT 'completed'"),
                    ("status_message", "VARCHAR(255) DEFAULT 'Completed'"),
                    ("error_message", "TEXT"),
                ]
                for col_name, col_type in columns_to_add:
                    if col_name not in existing_cols:
                        conn.execute(db.text(f"ALTER TABLE document ADD COLUMN {col_name} {col_type}"))

                # Ensure attachments column exists on message table
                existing_msg_cols = {c["name"] for c in inspector.get_columns("message")}
                if "attachments" not in existing_msg_cols:
                    conn.execute(db.text("ALTER TABLE message ADD COLUMN attachments TEXT"))

                conn.commit()
        except Exception as e:
            print("DB migration notice:", e)
