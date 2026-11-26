import os
import time
import json
from flask import Blueprint, render_template, request, jsonify, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from extensions import db
from models import Conversation, Message
from llm import generate_reply, SYSTEM_PROMPT
from rag import retrieve_relevant_chunks  # RAG retrieval
from document_processor import extract_document  # Multimodal Vision AI + OCR

chat_bp = Blueprint("chat", __name__)

from config import Config
basedir = os.path.abspath(os.path.dirname(__file__))
ATTACHMENTS_DIR = getattr(Config, "ATTACHMENTS_FOLDER", os.path.join(basedir, "instance", "attachments"))
os.makedirs(ATTACHMENTS_DIR, exist_ok=True)


@chat_bp.route("/attachments/<path:filename>", methods=["GET"])
@login_required
def get_attachment(filename):
    return send_from_directory(ATTACHMENTS_DIR, filename)


def make_title(text, max_len=40):
    """
    Turns a user's first message into a short sidebar title.
    """
    text = text.strip().replace("\n", " ")
    if len(text) <= max_len:
        return text
    return text[:max_len].rstrip() + "..."


@chat_bp.route("/")
@login_required
def index():
    return render_template("index.html", username=current_user.username)


@chat_bp.route("/conversations", methods=["GET"])
@login_required
def list_conversations():
    convos = (
        Conversation.query.filter_by(user_id=current_user.id)
        .order_by(Conversation.created_at.desc())
        .all()
    )

    return jsonify(
        [
            {
                "id": c.id,
                "title": c.title or "New chat",
                "created_at": c.created_at.isoformat(),
            }
            for c in convos
        ]
    )


@chat_bp.route("/conversations/<int:convo_id>", methods=["GET"])
@login_required
def get_conversation(convo_id):
    convo = Conversation.query.filter_by(
        id=convo_id,
        user_id=current_user.id
    ).first()

    if convo is None:
        return jsonify({"error": "Not found"}), 404

    messages = []
    for m in convo.messages:
        atts = []
        if getattr(m, "attachments", None):
            try:
                atts = json.loads(m.attachments)
            except Exception:
                atts = []
        messages.append({
            "role": m.role,
            "content": m.content,
            "attachments": atts,
        })

    return jsonify(
        {
            "id": convo.id,
            "title": convo.title or "New chat",
            "messages": messages,
        }
    )


@chat_bp.route("/conversations/<int:convo_id>", methods=["DELETE"])
@login_required
def delete_conversation(convo_id):
    convo = Conversation.query.filter_by(
        id=convo_id,
        user_id=current_user.id
    ).first()

    if convo is None:
        return jsonify({"error": "Not found"}), 404

    db.session.delete(convo)
    db.session.commit()

    return jsonify({"status": "ok"})


@chat_bp.route("/chat", methods=["POST"])
@login_required
def chat():
    try:
        uploaded_images = []
        if request.is_json:
            data = request.get_json(force=True)
            user_input = (data.get("message") or "").strip()
            convo_id = data.get("conversation_id")
        else:
            user_input = (request.form.get("message") or "").strip()
            convo_id = request.form.get("conversation_id")
            uploaded_images = request.files.getlist("images") or request.files.getlist("image")

        if not user_input and not uploaded_images:
            return jsonify({"error": "Empty message"}), 400

        if not user_input and uploaded_images:
            user_input = "Please analyze and describe the attached image."

        # Existing conversation
        if convo_id:
            try:
                convo_id_int = int(convo_id)
                conversation = Conversation.query.filter_by(
                    id=convo_id_int,
                    user_id=current_user.id
                ).first()
            except (ValueError, TypeError):
                conversation = None

            if conversation is None:
                return jsonify({"error": "Conversation not found"}), 404

        # New conversation
        else:
            conversation = Conversation(user_id=current_user.id)
            db.session.add(conversation)
            db.session.commit()

        # Process and store uploaded image attachments
        saved_attachments = []
        image_analysis_blocks = []

        for img_file in uploaded_images:
            if not img_file or not img_file.filename:
                continue
            sec_name = secure_filename(img_file.filename)
            ext = sec_name.rsplit(".", 1)[-1].lower() if "." in sec_name else ""
            if ext not in {"png", "jpg", "jpeg", "webp", "bmp", "tiff"}:
                continue

            timestamp = int(time.time() * 1000)
            stored_name = f"u{current_user.id}_{timestamp}_{sec_name}"
            save_path = os.path.join(ATTACHMENTS_DIR, stored_name)
            img_file.save(save_path)

            att_url = f"/attachments/{stored_name}"
            saved_attachments.append({"filename": sec_name, "url": att_url})

            # Process image using existing Multimodal Vision AI + RapidOCR
            try:
                pages = extract_document(save_path, sec_name)
                if pages and pages[0].get("text"):
                    image_analysis_blocks.append(
                        f"[Direct Attached Image: {sec_name}]\n{pages[0]['text']}"
                    )
            except Exception as err:
                print(f"Error analyzing attached image {sec_name}: {err}")

        is_first_message = len(conversation.messages) == 0

        user_msg = Message(
            conversation_id=conversation.id,
            role="user",
            content=user_input,
            attachments=json.dumps(saved_attachments) if saved_attachments else None,
        )
        db.session.add(user_msg)

        if is_first_message:
            conversation.title = make_title(user_input)

        db.session.commit()

        recent_messages = (
            Message.query.filter_by(
                conversation_id=conversation.id
            )
            .order_by(Message.created_at.desc())
            .limit(10)
            .all()
        )

        recent_messages.reverse()

        # RAG retrieval from user's uploaded knowledge base (gracefully handled if empty or on fresh deploy)
        try:
            relevant_chunks = retrieve_relevant_chunks(current_user.id, user_input)
        except Exception as rag_err:
            print(f"Notice: RAG retrieval error for user {current_user.id}: {rag_err}")
            relevant_chunks = []

        history_for_model = [SYSTEM_PROMPT]

        context_sections = []
        if image_analysis_blocks:
            context_sections.append(
                "The user has attached the following image(s) directly to this message:\n\n"
                + "\n\n".join(image_analysis_blocks)
            )
        if relevant_chunks:
            # If user directly attached an image, filter out weak document chunks that just happened to match words like 'image' or 'upload'
            if image_analysis_blocks:
                filtered_chunks = [c for c in relevant_chunks if c.get("distance", 1.0) <= 0.70]
            else:
                filtered_chunks = relevant_chunks

            if filtered_chunks:
                context_sections.append(
                    "Relevant passages from user's knowledge base:\n\n"
                    + "\n\n".join(
                        f"[Source: {chunk['filename']}, Page {chunk.get('page_number', 1)}]\n{chunk['content']}"
                        for chunk in filtered_chunks
                    )
                )

        if context_sections:
            context_block = "\n\n---\n\n".join(context_sections)
            history_for_model.append(
                {
                    "role": "system",
                    "content": (
                        "Context for the user's message:\n\n"
                        + context_block
                        + "\n\nInstructions:\n"
                        "- If the user attached an image, focus primarily on the attached image's visual understanding and OCR descriptions to clearly, accurately, and thoroughly answer the user's question.\n"
                        "- Cite document sources naturally when relevant.\n"
                        "- If document passages are irrelevant to the user's question, disregard them."
                    ),
                }
            )

        history_for_model += [
            {
                "role": m.role,
                "content": m.content
            }
            for m in recent_messages
        ]

        try:
            response_text = generate_reply(history_for_model)

        except Exception as e:
            print("Groq Error:", e)
            err_msg = str(e)
            if not os.getenv("GROQ_API_KEY") or "GROQ_API_KEY" in err_msg or "api_key" in err_msg.lower():
                return jsonify({
                    "error": "GROQ_API_KEY is missing or invalid in your Render environment variables. Please add GROQ_API_KEY in the Render Dashboard (under Service -> Environment tab)."
                }), 200

            return jsonify({
                "error": f"AI service error: {err_msg}"
            }), 200

        bot_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_text
        )
        db.session.add(bot_msg)

        db.session.commit()

        return jsonify(
            {
                "response": response_text,
                "conversation_id": conversation.id,
                "title": conversation.title,
                "attachments": saved_attachments,
            }
        )

    except Exception as top_err:
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": f"Server processing error: {str(top_err)}"
        }), 200