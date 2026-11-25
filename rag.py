"""
RAG (Retrieval-Augmented Generation) support.

Handles large-file uploads, background multimodal processing (PDF, DOCX, PPTX,
TXT, MD, and image formats PNG/JPG/WEBP), OCR for scanned pages and charts,
page-preserving vector indexing, and status polling.
"""

import os
import time
import threading
from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from extensions import db
from models import Document
import vector_store
from document_processor import (
    ALLOWED_EXTENSIONS,
    is_allowed_file,
    compute_file_hash,
    extract_document,
    chunk_document_pages,
)

rag_bp = Blueprint("rag", __name__)

# ----------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------
MAX_FILE_SIZE_MB = int(os.environ.get("MAX_FILE_SIZE_MB", "100"))

TOP_K_CHUNKS = 6                # how many chunks to feed the LLM per question
MAX_RELEVANT_DISTANCE = 0.92    # cosine distance cutoff - ignore weak matches


# ----------------------------------------------------------------------
# Background Document Processor Worker
# ----------------------------------------------------------------------
def _background_process_document(app, user_id, document_id, file_path, filename):
    """
    Runs in a background thread to process large files, multi-page PDFs,
    and image OCR without blocking the web request or causing timeouts.
    """
    with app.app_context():
        doc = Document.query.filter_by(id=document_id, user_id=user_id).first()
        if not doc:
            return

        def update_status(status, status_message):
            try:
                doc.status = status
                doc.status_message = status_message
                db.session.commit()
            except Exception as e:
                print(f"Status update error for doc {document_id}: {e}")

        def progress_callback(stage, current_num, total_num):
            if stage == "extracting":
                update_status("extracting", f"Extracting text from page {current_num} of {total_num}...")
            elif stage == "ocr":
                update_status("ocr", f"Performing OCR on visual content (page {current_num} of {total_num})...")
            elif stage == "vision":
                update_status("vision", "Analyzing visual content with Vision AI...")

        def index_progress_callback(indexed_count, total_count):
            percent = int((indexed_count / max(total_count, 1)) * 100)
            update_status("embedding", f"Indexing chunks ({indexed_count}/{total_count} - {percent}%)...")

        try:
            update_status("processing", "Analyzing document format and structure...")

            # 1. Multimodal content extraction (with OCR when needed)
            pages = extract_document(file_path, filename, progress_callback=progress_callback)
            if not pages:
                raise ValueError("No readable text or visual content could be extracted from this file.")

            doc.page_count = len(pages)
            update_status("processing", f"Extracted {len(pages)} pages/slides. Chunking content...")

            # 2. Intelligent page-preserving chunking
            chunks = chunk_document_pages(pages, filename=filename)
            if not chunks:
                raise ValueError("Extracted content could not be partitioned into searchable chunks.")

            doc.chunk_count = len(chunks)
            update_status("embedding", f"Generating embeddings for {len(chunks)} chunks...")

            # 3. Embed & store into Chroma vector database in batches
            vector_store.index_document(
                user_id=user_id,
                document_id=doc.id,
                filename=filename,
                chunks=chunks,
                progress_callback=index_progress_callback,
            )

            # 4. Mark completed
            doc.status = "completed"
            doc.status_message = f"Ready: {len(chunks)} chunks indexed across {len(pages)} pages."
            doc.error_message = None
            db.session.commit()
            print(f"Document {document_id} ({filename}) successfully indexed in background.")

        except Exception as err:
            print(f"Error processing document {document_id} ({filename}): {err}")
            doc.status = "failed"
            doc.error_message = str(err)
            doc.status_message = f"Processing failed: {str(err)}"
            db.session.commit()


IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp", "tiff"}

# ----------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------
@rag_bp.route("/documents", methods=["GET"])
@login_required
def list_documents():
    docs = (
        Document.query.filter_by(user_id=current_user.id)
        .order_by(Document.uploaded_at.desc())
        .all()
    )
    # Only return document files (PDF, DOC, DOCX, PPTX, TXT, MD); exclude standalone images
    doc_list = [
        d.to_dict()
        for d in docs
        if (d.file_type or "").lower() not in IMAGE_EXTENSIONS
    ]
    return jsonify(doc_list)


@rag_bp.route("/documents/<int:doc_id>/status", methods=["GET"])
@login_required
def get_document_status(doc_id):
    doc = Document.query.filter_by(id=doc_id, user_id=current_user.id).first()
    if not doc:
        return jsonify({"error": "Document not found"}), 404
    return jsonify(doc.to_dict())


@rag_bp.route("/documents/upload", methods=["POST"])
@login_required
def upload_document():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not is_allowed_file(file.filename):
        return jsonify({
            "error": "Unsupported file format. Supported: PDF, DOCX, PPTX, TXT, MD, PNG, JPG, JPEG, WEBP, BMP, TIFF."
        }), 400

    filename = secure_filename(file.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    # Ensure uploads directory
    upload_dir = current_app.config.get(
        "UPLOAD_FOLDER",
        os.path.join(current_app.root_path, "instance", "uploads")
    )
    os.makedirs(upload_dir, exist_ok=True)

    # Generate a unique storage path
    timestamp = int(time.time() * 1000)
    stored_filename = f"u{current_user.id}_{timestamp}_{filename}"
    file_path = os.path.join(upload_dir, stored_filename)

    # Save to disk in chunks to avoid high RAM usage on large files
    try:
        file.seek(0)
        bytes_written = 0
        while chunk := file.read(65536):
            bytes_written += len(chunk)
            if bytes_written > MAX_FILE_SIZE_MB * 1024 * 1024:
                # Cleanup partial file
                try:
                    os.remove(file_path)
                except OSError:
                    pass
                return jsonify({"error": f"File exceeds maximum allowed size of {MAX_FILE_SIZE_MB}MB."}), 400

        file.seek(0)
        file.save(file_path)
        file_size = os.path.getsize(file_path)
    except Exception as e:
        return jsonify({"error": f"Could not save file to disk: {e}"}), 500

    # Compute SHA-256 hash to detect duplicates
    file_hash = compute_file_hash(file_path)

    # Check if this exact file was already indexed and completed for this user
    existing_doc = Document.query.filter_by(
        user_id=current_user.id,
        file_hash=file_hash,
        status="completed"
    ).first()

    if existing_doc:
        # Clean up the newly uploaded duplicate copy
        try:
            os.remove(file_path)
        except OSError:
            pass
        return jsonify({
            **existing_doc.to_dict(),
            "duplicate": True,
            "message": f"'{filename}' has already been uploaded and indexed."
        }), 200

    # 1. Record Document in DB with status 'processing'
    document = Document(
        user_id=current_user.id,
        filename=filename,
        file_path=file_path,
        file_size=file_size,
        file_hash=file_hash,
        file_type=ext,
        status="processing",
        status_message="Document queued for background processing...",
    )
    db.session.add(document)
    db.session.commit()

    # 2. Launch background processing thread
    thread = threading.Thread(
        target=_background_process_document,
        args=(
            current_app._get_current_object(),
            current_user.id,
            document.id,
            file_path,
            filename,
        ),
        daemon=True,
    )
    thread.start()

    return jsonify(document.to_dict()), 202


@rag_bp.route("/documents/<int:doc_id>/reprocess", methods=["POST"])
@login_required
def reprocess_document(doc_id):
    """Allows reprocessing an interrupted or failed document."""
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first()
    if not document:
        return jsonify({"error": "Document not found"}), 404

    if not document.file_path or not os.path.exists(document.file_path):
        return jsonify({"error": "Original file is no longer on disk. Please upload again."}), 400

    document.status = "processing"
    document.status_message = "Reprocessing queued..."
    document.error_message = None
    db.session.commit()

    thread = threading.Thread(
        target=_background_process_document,
        args=(
            current_app._get_current_object(),
            current_user.id,
            document.id,
            document.file_path,
            document.filename,
        ),
        daemon=True,
    )
    thread.start()

    return jsonify(document.to_dict())


@rag_bp.route("/documents/<int:doc_id>", methods=["DELETE"])
@login_required
def delete_document(doc_id):
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first()
    if document is None:
        return jsonify({"error": "Not found"}), 404

    # Remove vector database chunks
    try:
        vector_store.delete_document(current_user.id, doc_id)
    except Exception as e:
        print(f"Notice deleting vector store chunks for doc {doc_id}: {e}")

    # Remove stored physical file if present
    if document.file_path and os.path.exists(document.file_path):
        try:
            os.remove(document.file_path)
        except OSError:
            pass

    db.session.delete(document)
    db.session.commit()

    return jsonify({"status": "ok"})


# ----------------------------------------------------------------------
# Retrieval (used by chat.py)
# ----------------------------------------------------------------------
def retrieve_relevant_chunks(user_id, query, top_k=TOP_K_CHUNKS, max_distance=MAX_RELEVANT_DISTANCE):
    """
    Semantic search over a user's vector database. Returns a list of
    {"content", "filename", "page_number", "distance"} dicts, or [] if
    nothing is relevant enough to the query.
    """
    return vector_store.search(user_id, query, top_k=top_k, max_distance=max_distance)
