# SmartBot AI — Complete Architecture, System Design & Technical Implementation Guide

---

## Table of Contents
1. [Section 1: Project Overview](#section-1-project-overview)
2. [Section 2: Complete Technology Stack](#section-2-complete-technology-stack)
3. [Section 3: Complete Project Folder Structure](#section-3-complete-project-folder-structure)
4. [Section 4: Complete Application Architecture](#section-4-complete-application-architecture)
5. [Section 5: Complete End-to-End Application Workflow](#section-5-complete-end-to-end-application-workflow)
6. [Section 6: Complete RAG Architecture and Concepts](#section-6-complete-rag-architecture-and-concepts)
7. [Section 7: PDF and Document Processing](#section-7-pdf-and-document-processing)
8. [Section 8: Image Upload and Multimodal Processing](#section-8-image-upload-and-multimodal-processing)
9. [Section 9: LLM and Prompt Engineering](#section-9-llm-and-prompt-engineering)
10. [Section 10: Database and Data Management](#section-10-database-and-data-management)
11. [Section 11: Important Code Explanation](#section-11-important-code-explanation)
12. [Section 12: API and Backend Workflow](#section-12-api-and-backend-workflow)
13. [Section 13: Frontend and User Interface Workflow](#section-13-frontend-and-user-interface-workflow)
14. [Section 14: Error Handling, Security and Performance](#section-14-error-handling-security-and-performance)
15. [Section 15: Complete Workflow Diagrams](#section-15-complete-workflow-diagrams)
16. [Section 16: Important Concepts to Learn](#section-16-important-concepts-to-learn)
17. [Section 17: Project Interview Preparation (Questions, Answers & Presentation Pitches)](#section-17-project-interview-preparation)
18. [Section 18: Final Project Summary](#section-18-final-project-summary)

---

## Section 1: Project Overview

### What is SmartBot AI?
**SmartBot AI** is an enterprise-grade, multimodal Retrieval-Augmented Generation (RAG) conversational platform. It enables users to have natural language conversations with an advanced AI that can simultaneously utilize broad general knowledge, search and synthesize information from uploaded private company documents (PDFs, Word documents, PowerPoint presentations, and Markdown files), and analyze standalone images or visual graphics (charts, screenshots, and diagrams) through state-of-the-art computer vision and Optical Character Recognition (OCR).

### What Problem Does This Project Solve?
Standard Large Language Models (like generic ChatGPT) suffer from two major fundamental limitations:
1. **Knowledge Cutoffs and Privacy Blindspots:** Standard LLMs do not know about your private company files, internal documents, financial statements, contracts, or resumes because they were never trained on your confidential data.
2. **Hallucinations:** When asked specific factual questions about internal procedures, dates, metrics, or slide contents, generic models often guess or invent convincing but false statements.
3. **Document-Only Inflexibility:** Many existing simple RAG tools are rigid—if no document is uploaded, they fail or refuse to answer general programming, writing, or everyday questions.
4. **Multimodal Blindness:** Traditional chatbots process plain text only. Real-world documents and business interactions frequently involve scanned physical invoices, presentation charts, infographics, and UI screenshots that require both visual scene comprehension and high-accuracy text extraction.

SmartBot AI bridges this gap by combining:
- A high-speed, local neural vector database (**ChromaDB** with ONNX embeddings) for private documents.
- An asynchronous multimodal extraction engine (**RapidOCR** + **Groq Vision Qwen 2.5 27B** + **pypdfium2**).
- An ultra-fast LLM inference backbone (**Groq `openai/gpt-oss-20b`**).
- A responsive, ChatGPT-style web application supporting multi-user authentication, persistent conversation history, and live image upload previews.

### Why Did We Build This Project?
To provide organizations, researchers, and professionals with a self-hosted, secure, and intuitive tool that turns complex, multi-format documentation into interactive, instant knowledge without uploading company data to unknown third-party vector clouds or relying on manual reading of hundreds of pages.

### Main Features at a Glance
- **Multi-Format Document Ingestion:** Full support for PDF (`.pdf`), Microsoft Word (`.docx`), PowerPoint (`.pptx`), plain text (`.txt`), and Markdown (`.md`).
- **Scanned & Visual Document OCR:** Automatically detects image-heavy or scanned pages in PDFs and applies OCR via ONNX runtime without user intervention.
- **ChatGPT-Style Image Upload Previews:** Upload individual image files (`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tiff`) directly in the chat input. Preview thumbnails appear in a horizontal row with circular removal buttons (×), supporting drag, file picking, and clipboard pasting (`Ctrl+V`).
- **Multimodal Visual Scene Understanding:** Uses Groq Vision models to comprehend screenshots, flowcharts, architectures, and tabular charts.
- **Hybrid Intent-Aware RAG Retrieval:** Features page-intent matching (e.g., *"What is on page 3?"*), image-intent prioritization (e.g., *"What does this diagram show?"*), and dense cosine semantic vector search.
- **Clean, Professional Response Formatting:** Markdown tables with centered bold headers, code blocks with syntax highlighting and instant "Copy" buttons, and source-grounded answers.
- **User Authentication & Isolation:** Session-managed login and registration with Bcrypt-grade password hashing; each user's vector embeddings, documents, and chat histories are strictly isolated.
- **Persistent Conversation History:** Chats are auto-titled based on the user's first query and saved in SQLite/PostgreSQL with message attachment persistence.
- **Dedicated "My Documents" Sidebar:** Clean, organized document management allowing users to view indexed files and delete them from disk and the vector store with one click.

### Who Can Use This Application?
- **Enterprises & Teams:** For searching employee handbooks, compliance policies, standard operating procedures, and product specifications.
- **Legal & Financial Analysts:** For extracting clauses, quarterly balance sheets, financial figures, and auditing scanned PDF contracts.
- **Students & Researchers:** For querying academic papers, literature reviews, lecture slide decks, and thesis materials.
- **Developers:** For reading technical documentation, software architecture diagrams, and debugging code snippets.

---

## Section 2: Complete Technology Stack

Every technology in SmartBot AI is selected for speed, local privacy, minimal latency, and robust production stability.

| Technology / Library | Version / Spec | Primary Role in Project | Why Used & How It Communicates |
| :--- | :---: | :--- | :--- |
| **Python** | `3.10+` | Core Backend Language | Powers the entire server, AI orchestration, file processing, and database pipelines. |
| **Flask** | `3.0+` | Web Application Framework | Lightweight WSGI web framework. Organizes code into modular Blueprints (`auth_bp`, `chat_bp`, `rag_bp`). Handles HTTP routing, JSON APIs, and server-rendered templates. |
| **Gunicorn** | `21.2+` | Production WSGI Server | High-performance multi-worker HTTP server for Linux/cloud deployments (Render, Heroku). |
| **Flask-SQLAlchemy** | `3.1+` | Relational ORM | Maps Python classes (`User`, `Conversation`, `Message`, `Document`) to SQL relational tables. Manages migrations, relationships, and cascade deletions. |
| **SQLite / PostgreSQL** | SQLite 3 (Dev) / Postgres (Prod) | Relational Database | Stores user credentials, session info, conversation threads, message contents, attachment paths, and document upload statuses. Configured via `DATABASE_URL`. |
| **Flask-Login** | `0.6+` | Authentication & Session Manager | Manages secure, cookie-based user sessions, `@login_required` decorators, and user loader mechanisms. |
| **Werkzeug** | `3.0+` | Security & Utility Engine | Provides secure password hashing (`generate_password_hash`, `check_password_hash`) and secure filename sanitization (`secure_filename`). |
| **ChromaDB** | `0.4+` | Local Vector Database | Stores high-dimensional document text embeddings into persistent HNSW cosine index structures (`instance/vector_store/`). Performs similarity searches. |
| **all-MiniLM-L6-v2** | ONNX Runtime (384-dim) | Neural Embedding Model | Converts text chunks into 384-dimensional dense semantic vectors locally on CPU via `chromadb.utils.embedding_functions.ONNXMiniLM_L6_V2`. Zero external API cost. |
| **Scikit-Learn** | `1.3+` | Fallback Vectorization | Provides `HashingVectorizer` (384-dim, n-gram 1-2) if local ONNX neural dependencies fail to load, guaranteeing zero downtime. |
| **Groq Cloud API** | `groq 0.9+` | Ultra-Fast LLM & Vision Provider | Provides lightning-fast token generation using Groq's custom LPU (Language Processing Unit) hardware. Powers both the conversational LLM and Vision AI. |
| **openai/gpt-oss-20b** | LLM on Groq | Primary Language Model | 20-billion parameter open-weights model hosted on Groq LPUs. Synthesizes answers from retrieved context and conversation history. |
| **qwen/qwen3.8-27b** | Multimodal Vision on Groq | Vision Understanding AI | Analyzes uploaded images, diagrams, charts, and infographics; returns detailed structural descriptions of scenes and text. |
| **RapidOCR** | `rapidocr-onnxruntime` | Optical Character Recognition | High-speed, local ONNX-based OCR engine. Extracts text from scanned PDFs and image files without requiring external Tesseract binaries. |
| **pypdfium2** | `4.28+` | High-Speed PDF Engine | Fast, robust PDF renderer and text parser based on Google's PDFium. Renders scanned pages to high-DPI images for OCR. |
| **pypdf** | `4.0+` | Secondary PDF Fallback | Pure-Python PDF extraction library used as a secondary safety fallback. |
| **python-docx** | `1.1+` | Word Document Extractor | Reads structured Word `.docx` files, parsing body paragraphs and extracting tables into clean Markdown formats. |
| **python-pptx** | `0.6+` | PowerPoint Deck Extractor | Reads `.pptx` slides, extracting text shapes, embedded slide tables, and presenter notes. |
| **Pillow (PIL)** | `10.0+` | Image Preprocessing Engine | Decodes, transposes EXIF orientation, validates, resizes, and converts image formats for Vision AI and OCR processing. |
| **HTML5 / CSS3 / Vanilla JS** | Modern Standards | Frontend Web Interface | Clean, dependency-free frontend with native Fetch API, CSS variables for Light/Dark themes, flexbox layouts, and custom animations. |
| **Marked.js** | CDN (`marked.min.js`) | Client-Side Markdown Parser | Converts raw LLM Markdown into semantic HTML (tables, code blocks, lists, headings). |
| **DOMPurify** | CDN (`purify.min.js`) | Client-Side HTML Sanitizer | Sanitizes parsed HTML before DOM insertion to prevent Cross-Site Scripting (XSS) vulnerabilities. |

---

## Section 3: Complete Project Folder Structure

Below is the verified, exact directory structure of the SmartBot AI project:

```text
Chatbot_RAG-main/
│
├── .env                              # Environment configuration (API keys, ports, secrets)
├── .gitignore                        # Git exclusion rules
├── app.py                            # Application entry point & factory function (create_app)
├── auth.py                           # Blueprint for authentication (login, register, logout)
├── chat.py                           # Blueprint for chat operations, attachments & message generation
├── config.py                         # Centralized configuration class (paths, DB URI, size limits)
├── document_processor.py             # Multimodal parsing engine (PDF, DOCX, PPTX, Images, OCR, Chunking)
├── extensions.py                     # Instantiation of shared Flask extensions (db, login_manager)
├── llm.py                            # Groq API client initialization, system prompts & reply generation
├── models.py                         # SQLAlchemy database models (User, Conversation, Message, Document)
├── Procfile                          # Deployment configuration for web servers (Gunicorn)
├── rag.py                            # Blueprint for RAG background ingestion, polling & document retrieval
├── README.md                         # General repository readme
├── requirements.txt                  # Python package dependencies
├── runtime.txt                       # Cloud Python runtime specification (e.g. python-3.10.12)
├── test_models.py                    # Unit verification script for database relationships
│
├── assets/                           # Project visual assets, icons, and diagrams
│
├── instance/                         # Persistent local storage created at runtime
│   ├── attachments/                  # Direct image attachments uploaded by users in chat
│   ├── uploads/                      # Raw uploaded document files (PDF, DOCX, PPTX, etc.)
│   ├── vector_store/                 # ChromaDB persistent vector database files
│   └── rag_chatbot.db                # SQLite relational database file (when running locally)
│
├── static/                           # Client-side static assets served directly by Flask
│   ├── css/
│   │   └── style.css                 # Master stylesheet (theme variables, tables, previews, bubbles)
│   └── js/
│       └── script.js                 # Master client-side script (API fetch, UI rendering, event handling)
│
└── templates/                        # Server-rendered Jinja2 HTML templates
    ├── index.html                    # Main chat interface shell (sidebar, chat area, input bar)
    ├── login.html                    # User sign-in interface
    └── register.html                 # New account creation interface
```

### Detailed File & Module Explanations

- **`app.py`**: The application launcher. Implements the Flask Application Factory pattern (`create_app()`). Configures app parameters from `Config`, initializes database and authentication managers, registers Blueprints (`auth_bp`, `chat_bp`, `rag_bp`), defines the user loader callback, executes database schema verification, and runs the WSGI development server.
- **`config.py`**: Contains the `Config` class. Loads secrets from `.env`, formats PostgreSQL vs SQLite connection strings, sets the maximum request payload size (`MAX_CONTENT_LENGTH = 100MB`), and specifies the upload directory path.
- **`extensions.py`**: Decouples extension instantiation from application creation to prevent circular Python imports. Houses the singleton instances of `SQLAlchemy()` and `LoginManager()`.
- **`models.py`**: Defines four primary relational models: `User` (credentials and password hashing), `Conversation` (chat sessions and auto-generated titles), `Message` (chat messages, roles, and JSON-encoded attachment paths), and `Document` (uploaded files, file hashes, statuses, and chunk counts). Also includes `init_db_schema()` for non-destructive table column upgrades.
- **`auth.py`**: Manages user authentication routes: `GET/POST /register`, `GET/POST /login`, and `GET /logout`. Handles form validation, credential verification via Werkzeug hashes, and session establishment via Flask-Login.
- **`chat.py`**: Manages the conversational flow. Contains routes for rendering the main interface (`GET /`), serving message attachments (`GET /attachments/<filename>`), listing conversations (`GET /conversations`), fetching chat history (`GET /conversations/<id>`), deleting chats (`DELETE /conversations/<id>`), and processing user messages (`POST /chat`). Ingests multipart image attachments, coordinates RAG chunk retrieval, constructs the model prompt, calls the LLM, and auto-generates conversation titles.
- **`document_processor.py`**: The core extraction and multimodal processing library. Contains functions for text normalization (`clean_text`), local OCR via RapidOCR (`ocr_image`), format-specific extractors for PDF (`pypdfium2`), DOCX (`python-docx`), PPTX (`python-pptx`), TXT/MD, and standalone images (`analyze_image_with_vision` + OCR). Implements sliding-window chunking (`chunk_document_pages`) with page tracking and SHA-256 duplicate calculation.
- **`vector_store.py`**: Manages ChromaDB persistence and neural vector embeddings. Initializes the ONNX MiniLM-L6-v2 embedding model, provides versioned collections per user (`user_{user_id}_docs_v2`), detects page queries and image queries via regex patterns, performs hybrid ranking, and handles document chunk deletions.
- **`rag.py`**: Contains the document ingestion web layer. Implements streaming file uploads up to 100MB, launches asynchronous background processing threads (`_background_process_document`), tracks progress stages (`extracting`, `ocr`, `vision`, `embedding`, `completed`, `failed`), serves status polling endpoints (`GET /documents/<id>/status`), manages document listing for the sidebar (`GET /documents`), and provides the query retrieval bridge (`retrieve_relevant_chunks`).
- **`llm.py`**: Manages the Groq API client connection. Contains the comprehensive `SYSTEM_PROMPT` configuring the AI assistant's persona, grounding rules, Markdown table standards, and code formatting rules. Implements `generate_reply()` using Groq's high-speed inference.
- **`templates/index.html`**: The single-page application structure. Houses the left sidebar (Chat History, My Documents, User Profile), the top header (sidebar toggle and theme toggle), the message scroll window, and the input bar (image preview tray, upload chips, attach button, textarea, send button).
- **`static/css/style.css`**: Professional CSS stylesheet. Features complete CSS custom property themes for Light and Dark modes, custom scrollbars, Markdown table wrappers, code block headers with copy buttons, image preview cards, and responsive mobile overlays.
- **`static/js/script.js`**: The interactive frontend controller. Handles Markdown parsing via Marked.js, HTML sanitization via DOMPurify, clipboard image paste events, ChatGPT-style image preview cards, upload progress polling, asynchronous chat submissions via `fetch()`, and real-time DOM message rendering.

---

## Section 4: Complete Application Architecture

SmartBot AI follows a modular, decoupled **Model-View-Controller / Service** architecture organized into four primary operational tiers:

```
+-------------------------------------------------------------------------------+
|                             CLIENT / PRESENTATION TIER                        |
|   index.html | style.css | script.js | Marked.js | DOMPurify | Theme Engine   |
+-------------------------------------------------------------------------------+
                                      |
                         HTTP / REST API (JSON & Multipart)
                                      |
+-------------------------------------------------------------------------------+
|                            APPLICATION / ROUTING TIER                         |
|   Flask Application Factory (app.py) | Configuration Manager (config.py)     |
|   - auth_bp (auth.py)  : /login, /register, /logout                           |
|   - chat_bp (chat.py)  : /chat, /conversations, /attachments                  |
|   - rag_bp  (rag.py)   : /documents/upload, /documents/status, /documents     |
+-------------------------------------------------------------------------------+
                                      |
        +-----------------------------+-----------------------------+
        |                                                           |
+--------------------------------+         +------------------------------------+
|     BUSINESS LOGIC & ENGINE    |         |        STORAGE & PERSISTENCE       |
|  - document_processor.py       |         |  - models.py (SQLAlchemy ORM)      |
|    * RapidOCR (Local ONNX)     |         |    * SQLite (Local: chatbot.db)    |
|    * pypdfium2 PDF Parser      |         |    * PostgreSQL (Production)       |
|    * python-docx & python-pptx |         |    * Tables: User, Conversation,   |
|    * Page-Preserving Chunking  |         |      Message, Document             |
|  - vector_store.py             |         +------------------------------------+
|    * ChromaDB Persistent Store |                                  |
|    * ONNX MiniLM-L6-v2 Embed   |         +------------------------------------+
|    * Hybrid Page & Intent Match|         |        FILESYSTEM STORAGE          |
|  - llm.py                      |         |  - instance/uploads/               |
|    * Groq API Client           |         |  - instance/attachments/           |
|    * System Prompt Builder     |         |  - instance/vector_store/          |
+--------------------------------+         +------------------------------------+
        |
+-------------------------------------------------------------------------------+
|                            EXTERNAL AI / ACCELERATION                         |
|   Groq High-Speed LPU Cloud:                                                  |
|   - openai/gpt-oss-20b  (Conversational Reasoning & Synthesis)               |
|   - qwen/qwen3.8-27b    (Multimodal Vision Scene Understanding)               |
+-------------------------------------------------------------------------------+
```

### Component Breakdown
1. **Presentation Tier:** A responsive web client running modern JavaScript. Uses Marked.js for fast Markdown compilation and DOMPurify for security sanitization. All interactions (chat, document uploads, image previews, conversation switching) occur dynamically via asynchronous `fetch()` requests without full-page reloads.
2. **Routing & Application Tier:** Three Flask Blueprints separate authentication, conversational logic, and document ingestion. Session cookies signed with secret keys verify user identities on every request via Flask-Login.
3. **Engine & Logic Tier:** Dedicated modules isolate document extraction (`document_processor.py`), vector similarity indexing (`vector_store.py`), and LLM prompting (`llm.py`). Heavy file parsing runs asynchronously in background worker threads to keep web endpoints non-blocking.
4. **Storage Tier:** Combines relational storage (SQLite/PostgreSQL) for structured user and conversation records with a vector database (ChromaDB) for high-dimensional semantic search and a localized filesystem for uploaded documents and images.
5. **AI Inference Tier:** Groq's low-latency LPU cloud executes LLM text completions and multimodal vision evaluations at speeds exceeding 200+ tokens per second.

---

## Section 5: Complete End-to-End Application Workflow

To understand how the application functions in practice, let us trace the step-by-step lifecycle from initialization to question answering:

### Step 1: Server Startup
1. The developer or hosting environment executes `python app.py`.
2. Python executes `create_app()`:
   - Loads `.env` variables (e.g., `GROQ_API_KEY`, `SECRET_KEY`, `DATABASE_URL`).
   - Instantiates the Flask app and imports settings from `Config`.
   - Creates the necessary storage folders: `instance/uploads/`, `instance/attachments/`, and `instance/vector_store/`.
   - Binds `SQLAlchemy` and `LoginManager` to the app instance.
   - Registers the three Blueprints: `auth_bp`, `chat_bp`, and `rag_bp`.
   - Executes `init_db_schema()`: Verifies that tables (`user`, `conversation`, `message`, `document`) exist. If columns like `attachments` or `status` are missing, it applies non-destructive `ALTER TABLE` migrations.
3. The server begins listening on the specified port (default: 5000).

### Step 2: User Access & Authentication
1. The user navigates to `http://localhost:5000/`.
2. Flask-Login detects that no session cookie is present and redirects to `/login`.
3. If the user has no account, they click *"Sign up"*, filling in username, email, and password on `/register`.
4. `auth_bp.register` validates input, verifies that username/email are unique, hashes the password via `generate_password_hash()`, creates a `User` record, commits to the database, and redirects to `/login`.
5. On `/login`, the user submits credentials. `auth_bp.login` queries the database and calls `check_password_hash()`. If valid, `login_user(user)` issues an encrypted session cookie and redirects the user to the main chat interface (`/`).

### Step 3: Main Interface Loading
1. `chat_bp.index` verifies the session and renders `templates/index.html`, passing the username.
2. The browser loads `style.css` and `script.js`.
3. `script.js` immediately triggers two parallel asynchronous API calls:
   - `GET /conversations`: Retrieves the user's past chats. Renders them in the **"CHAT HISTORY"** sidebar.
   - `GET /documents`: Retrieves the user's uploaded knowledge-base documents. Renders them in the **"MY DOCUMENTS"** sidebar.
4. If conversations exist, the client automatically selects the most recent one via `selectConversation(id)`; otherwise, it displays a clean *"Start a new conversation"* empty state.

### Step 4: Document Upload & Ingestion
1. The user clicks the paperclip button in the chat bar and selects a PDF file (e.g., `financial_report.pdf`).
2. `script.js` detects the file extension is `.pdf` (document category) and calls `uploadDocument(file)`.
3. A progress chip appears above the input bar showing a spinning loader and *"Uploading..."*.
4. The client issues a `POST /documents/upload` with `multipart/form-data`.
5. `rag_bp.upload_document` executes:
   - Validates file extension against allowed types.
   - Streams the file to `instance/uploads/` in 64KB blocks to prevent memory spikes, enforcing the 100MB ceiling.
   - Computes a SHA-256 hash. If this exact file was already indexed for this user, it returns a duplicate notice immediately.
   - Creates a `Document` record in the database with `status = "processing"`.
   - Spawns a background worker thread (`_background_process_document`) and immediately responds to the client with `202 Accepted`.
6. The client enters a lightweight polling loop (`GET /documents/<id>/status` every 1.5 seconds), updating the chip status (e.g., *"Extracting page 1..."*, *"OCR scan..."*, *"Indexing..."*).
7. In the background thread:
   - `document_processor.extract_document()` parses the file. If pages have native text, it extracts it; if pages are scanned or image-based, it runs `RapidOCR`.
   - `document_processor.chunk_document_pages()` divides the pages into overlapping chunks of ~1000 characters, tagging each chunk with page number and document ID.
   - `vector_store.index_document()` generates 384-dimensional dense vectors using local ONNX embeddings and writes them to ChromaDB.
   - The thread marks the `Document` status as `"completed"`.
8. The next status poll receives `status: "completed"`. The client marks the chip as `"Ready"`, shows a confirmation toast, removes the chip after 3.5 seconds, and refreshes the **"MY DOCUMENTS"** sidebar list.

### Step 5: User Query & RAG Question Answering
1. The user types a question in the chat input: *"What was our total revenue in Q3 according to the report?"* and presses Enter.
2. `script.js` creates a user message bubble in the UI and displays a three-dot typing indicator.
3. The client sends a `POST /chat` with JSON containing `{ message: "...", conversation_id: 12 }`.
4. `chat_bp.chat` handles the request:
   - Saves the user message to the database: `Message(role="user", content="...")`.
   - If this is the first message of a new chat, auto-generates a title (e.g., *"What was our total revenue..."*) and saves it.
   - Queries `rag.retrieve_relevant_chunks(user_id, query)`.
   - `vector_store.search()` embeds the user query and searches the user's private Chroma collection. It computes cosine distances, filters out weak matches (distance > 0.92), and returns the top 6 relevant text passages.
   - Constructs the prompt history: Combines `SYSTEM_PROMPT` + relevant document passages + recent conversation history (last 10 messages) + the new user query.
   - Calls Groq API via `llm.generate_reply()`.
   - Groq's `openai/gpt-oss-20b` synthesizes an accurate answer grounded strictly in the provided report excerpts.
   - Saves the AI reply to the database: `Message(role="assistant", content="...")`.
   - Returns the answer JSON to the client.
5. `script.js` removes the typing indicator, passes the response through Marked.js and DOMPurify, wraps tables in scroll containers, adds copy buttons to code blocks, and smoothly scrolls to the bottom of the chat window.

---

## Section 6: Complete RAG Architecture and Concepts

### What is RAG?
**Retrieval-Augmented Generation (RAG)** is an AI architectural pattern that provides an LLM with external, authoritative information retrieved from a private knowledge base before generating an answer. 

```
               [ User Asks: "What is the policy on remote work?" ]
                                      |
                                      v
                        +---------------------------+
                        |  Convert Question to      |
                        |  Dense Vector Embedding   |
                        +---------------------------+
                                      |
                                      v
                        +---------------------------+
                        | Search ChromaDB for Most  |
                        | Similar Document Chunks   |
                        +---------------------------+
                                      |
                                      v
        [ Retrieved Excerpt: "Section 4.1: Employees may work remotely up to 3 days..." ]
                                      |
                                      v
+---------------------------------------------------------------------------------------+
| PROMPT SENT TO LLM:                                                                   |
| "You are SmartBot AI. Use the following context to answer the question:               |
| Context: [financial_policy.pdf, Page 4] Section 4.1: Employees may work remotely...   |
| Question: What is the policy on remote work?"                                         |
+---------------------------------------------------------------------------------------+
                                      |
                                      v
                    [ LLM Generates Grounded, Accurate Answer ]
```

### Why Do We Need RAG? (Traditional LLM vs. RAG)
| Capability / Feature | Traditional LLM (e.g. Pure ChatGPT) | SmartBot AI (RAG Implementation) |
| :--- | :--- | :--- |
| **Private Data Knowledge** | Zero knowledge of internal files, company slides, or resumes. | Full access to any uploaded PDF, Word, PowerPoint, or text file. |
| **Factual Accuracy** | Prone to hallucinations when asked about specific obscure facts. | Grounded in exact document excerpts; answers reflect provided text. |
| **Source Traceability** | Cannot cite specific internal document pages. | Mentions file sources and preserves page numbers internally. |
| **Cost & Scalability** | Retraining or fine-tuning models costs thousands of dollars and takes weeks. | Adding, updating, or deleting documents takes seconds at zero model fine-tuning cost. |
| **Data Privacy** | Requires sending entire company knowledge bases into vendor fine-tuning sets. | Embeddings and documents remain on local disk; only relevant snippets are sent for inference. |

### Core RAG Concepts Implemented in SmartBot AI

#### 1. Document Ingestion Pipeline
The series of automated steps that transforms raw files on disk into searchable vector representations. In SmartBot AI, this is handled by `rag.py` and `document_processor.py`.

#### 2. Text Normalization & Cleaning (`clean_text`)
Raw documents—especially scanned files and PDFs—contain unprintable control codes, broken hyphenations, irregular whitespaces, and OCR errors.
- **Implementation in `document_processor.py` (lines 90–107):**
  - Removes null bytes and control characters (`\x00` to `\x1f`).
  - Converts bullet characters (`·`, `•`, `|`) into clean spaces.
  - Fixes joined words (e.g., `ESTABLISHED2017` -> `ESTABLISHED 2017`).
  - Corrects common OCR numeral substitutions where the capital letter `O` was misread as a zero (e.g., `2O17` -> `2017`, `2O24` -> `2024`).

#### 3. Intelligent Document Chunking (`chunk_document_pages`)
An LLM has a finite context window and searching an entire 50-page PDF at once is slow and imprecise. Chunking breaks large documents into smaller, coherent units.
- **Strategy:** Sliding-window character chunking with overlap.
- **Parameters:**
  - `target_chunk_size = 1000` characters (~150 to 200 words).
  - `chunk_overlap = 200` characters.
- **Why Overlap is Essential:** If a sentence containing a vital fact is cut in half at character 1000, the meaning could be lost. An overlap of 200 characters guarantees that boundary sentences appear completely in both chunk $N$ and chunk $N+1$.
- **Page Preservation:** Chunks are grouped on a per-page basis. Every chunk retains metadata tracking its original source page:
  ```python
  {
      "text": "...chunk content...",
      "page_number": 4,
      "chunk_index": 12,
      "source_type": "pdf"
  }
  ```

#### 4. Dense Vector Embeddings (`all-MiniLM-L6-v2`)
Computers cannot directly compare the conceptual meaning of raw text strings. An embedding model converts a piece of text into a list of floating-point numbers (a vector) where semantically similar meanings sit close to each other in mathematical space.
- **Model:** `all-MiniLM-L6-v2` executed via local ONNX runtime.
- **Dimensions:** 384 dimensions.
- **Example:**
  - The vector for *"What is the annual revenue?"* is mathematically close to *"Company total sales for the year"*, even though they share almost no identical words.
- **Implementation in `vector_store.py` (lines 50–60):**
  ```python
  def embed_texts(texts: List[str]) -> List[List[float]]:
      fn = get_embedding_function()
      if fn:
          return fn(texts)
      return _fallback_vectorizer.transform(texts).toarray().tolist()
  ```

#### 5. Vector Database Storage (ChromaDB)
ChromaDB stores the 384-dimensional vectors along with their corresponding text chunks and metadata in a persistent directory (`instance/vector_store/`).
- **Indexing Method:** Hierarchical Navigable Small World (HNSW) graph index.
- **Distance Metric:** Cosine Distance ($1 - \text{Cosine Similarity}$).
  - Distance $0.0$: Identical meaning.
  - Distance $1.0$: Completely unrelated.
- **User Isolation:** Each user has their own versioned collection:
  `user_{user_id}_docs_v2`. User A can never search or view User B's vectors.

#### 6. Hybrid & Intent-Aware Retrieval (`vector_store.search`)
SmartBot AI does not rely purely on generic vector similarity. It implements a multi-stage **Hybrid Retrieval Pipeline**:
1. **Page-Intent Exact Match:**
   - Detects queries inquiring about specific pages (e.g., *"first page"*, *"cover page"*, *"page 5"*).
   - Uses regex patterns (`PAGE_INTENT_PATTERNS`) to extract the target page number.
   - Fetches all chunks on that page directly from Chroma using `where={"page_number": target_page}` and assigns them a high priority score (`distance = 0.05`).
2. **Image-Intent Priority Match:**
   - Detects queries about visual media (e.g., *"image"*, *"chart"*, *"screenshot"*, *"diagram"*).
   - Searches chunks tagged with `is_image: 1` or containing `[Image Document: ...]`.
   - Applies an amplified relevance boost (`priority_dist = min(0.05 + 0.15 * raw_dist, 0.25)`), guaranteeing that visual explanations outrank generic body text.
3. **Neural Semantic Search:**
   - Generates a 384-dimensional vector for the user query.
   - Queries Chroma for the nearest chunks.
   - Enforces a strict cosine cutoff: `max_distance = 0.92`. Any chunk with a distance greater than 0.92 is discarded as irrelevant noise.
4. **Deduplication & Ranking:**
   - Combines matches, deduplicates identical texts, sorts by distance ascending (lowest distance = highest relevance), and returns the top 6 chunks.

#### 7. Prompt Assembly & Hallucination Guardrails
Implemented in `chat.py` (lines 210–252) and `llm.py` (lines 20–44):
- The system prompt instructs the model:
  - If document context is present, ground your answer in it and cite sources.
  - If visual image context is present, explain what the graphic represents.
  - If no documents are uploaded, or if the question is general (e.g., Python code, general knowledge), answer freely from general intelligence. Never claim *"I can only answer from uploaded documents"* when no documents are involved.
  - When image attachments are present directly in the current chat message, weak document chunks (distance > 0.70) are filtered out to prevent irrelevant document text from distracting the vision explanation.

---

## Section 7: PDF and Document Processing

The document ingestion engine in `document_processor.py` supports five major document types through custom parsing pipelines:

```
[ User Uploads File ]
          |
          v
+-----------------------------------+
|  File Type Inspection (Extension) |
+-----------------------------------+
   |         |           |        |
   | .pdf    | .docx     | .pptx  | .txt / .md
   v         v           v        v
[pypdfium2] [python-    [python- [Multi-Encoding
+ RapidOCR  docx]        pptx]    Text Reader]
   |         |           |        |
   +---------+-----------+--------+
             |
             v
+-----------------------------------+
|  Clean & Normalize Text Strings   |
+-----------------------------------+
             |
             v
+-----------------------------------+
|  Page-Preserving Sliding Chunking |
|  (~1000 chars, 200 char overlap)  |
+-----------------------------------+
             |
             v
+-----------------------------------+
|  ChromaDB Batch Embedding (ONNX)  |
+-----------------------------------+
```

### 1. PDF Processing Pipeline (`_extract_pdf`)
- **Primary Engine:** `pypdfium2` (Google PDFium wrapper).
- **Text Layer Extraction:** Iterates through pages (1-indexed). Extracts native selectable text.
- **Scanned Page Detection & OCR:**
  - If a page contains fewer than 40 characters of native text, the system recognizes it as a scanned image, photographed document, or graphic slide.
  - It renders the page to a high-resolution PIL image using a rendering scale of `2.0` (144 DPI) for optimal OCR clarity.
  - Invokes `ocr_image()` via RapidOCR. The detected text lines are concatenated and tagged:
    ```
    [Page 2 OCR Scanned Content]:
    ...extracted text...
    ```
- **Fallback Engine:** If `pypdfium2` fails or is unavailable, it gracefully falls back to `pypdf.PdfReader`.

### 2. Microsoft Word Processing Pipeline (`_extract_docx`)
- **Engine:** `python-docx`.
- **Paragraphs:** Extracts all body paragraphs, normalizing whitespace.
- **Table Extraction:** Iterates over all embedded document tables. Extracts cell values and formats them into clean GitHub-flavored Markdown tables:
  ```markdown
  | Header 1 | Header 2 |
  | Data 1   | Data 2   |
  ```
  This preserves the tabular relationship of data so the LLM can interpret financial or statistical tables accurately.

### 3. PowerPoint Deck Processing Pipeline (`_extract_pptx`)
- **Engine:** `python-pptx`.
- **Slide Iteration:** Treats each slide as a distinct page (`page_number = slide_idx + 1`).
- **Shape Parsing:** Extracts text frames from titles, subtitles, text boxes, and callouts.
- **Embedded Slide Tables:** Formats table shapes into Markdown tables.
- **Presenter Notes:** Inspects `slide.notes_slide.notes_text_frame` and appends speaker notes under `[Presenter Notes]: ...`.

### 4. Plain Text & Markdown Pipeline (`_extract_txt_md`)
- Reads raw text files with dynamic multi-encoding fallbacks: attempts `utf-8`, followed by `utf-8-sig` (handling Windows BOM markers), and `latin-1`.

### 5. Document Management & Deletion
- **Endpoint:** `DELETE /documents/<int:doc_id>` in `rag.py`.
- **Actions Executed:**
  1. Calls `vector_store.delete_document(user_id, doc_id)`, purging all related vectors from ChromaDB.
  2. Deletes the physical file stored on disk in `instance/uploads/`.
  3. Deletes the `Document` database record from SQLite/PostgreSQL.
  4. Cascading ensures zero orphan files or orphan vectors remain.

---

## Section 8: Image Upload and Multimodal Processing

SmartBot AI provides two distinct methods for processing visual information:

```
+-----------------------------------------------------------------------------------+
|                      MULTIMODAL PROCESSING IN SMARTBOT AI                         |
+-----------------------------------------------------------------------------------+
|  1. Standalone Chat Image Attachments     |  2. Document-Level Image Files        |
|     (JPG, PNG, WEBP in Chat Input)        |     (PNG, JPG uploaded via paperclip) |
|-------------------------------------------+---------------------------------------|
| - Previewed in live chat input area.      | - Processed into user's Chroma store. |
| - NOT listed in "MY DOCUMENTS" sidebar.   | - Chunks stored with is_image: 1.     |
| - Analyzed immediately for current turn.  | - Retrieved when user asks about      |
| - Persisted in message.attachments JSON.  |   historical charts/diagrams.         |
+-----------------------------------------------------------------------------------+
```

### 1. ChatGPT-Style Chat Input Image Preview
- **Supported Formats:** `.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tiff`.
- **Frontend Interaction (`script.js`):**
  - When files are selected via `#doc-upload-input`, `script.js` checks the extension against `IMAGE_EXTENSIONS`.
  - Image files do not trigger the document upload route. Instead, `URL.createObjectURL(file)` generates a local browser blob URL.
  - The image object `{ file, url, name }` is appended to the `pendingImages` array.
  - `renderImagePreviews()` renders a preview card (`.image-preview-card`) containing a 64x64 thumbnail and a circular remove button (`.image-preview-remove`).
  - Clicking the remove button revokes the blob URL and removes the item from the pending list.
  - Users can also paste images directly from the clipboard (`Ctrl+V`) into the chat textarea.

### 2. Image Submission & Storage (`chat.py`)
- When the user clicks **Send**:
  - `script.js` constructs a `FormData` object containing `message`, `conversation_id`, and all `images`.
  - The client displays the user bubble immediately with thumbnail previews (`.message-attachment-thumb`). Clicking a thumbnail opens the image full-size in a new browser tab.
  - The backend receives `request.files.getlist("images")`.
  - For each image, it creates a unique timestamped filename: `u{user_id}_{timestamp}_{filename}`.
  - Saves the image to `instance/attachments/`.
  - Records the relative URL `/attachments/{stored_name}` in the `Message` table as a JSON-encoded array:
    ```json
    [{"filename": "architecture.png", "url": "/attachments/u1_1795601256163_architecture.png"}]
    ```
  - Serves files through the authenticated endpoint `GET /attachments/<path:filename>`.

### 3. Dual-Engine Image Understanding (`document_processor.py`)
When an image is processed, it passes through a comprehensive dual analysis:
1. **Local RapidOCR (`ocr_image`):**
   - Extracts all verbatim text strings, table labels, button names, axis values, and headings using the ONNX-optimized OCR engine.
2. **Groq Multimodal Vision AI (`analyze_image_with_vision`):**
   - Uses the state-of-the-art `qwen/qwen3.8-27b` model on Groq.
   - The image is loaded via PIL, transposed for EXIF orientation, and resized if its dimensions exceed 1600px to optimize latency.
   - Converted to a base64-encoded JPEG buffer.
   - The vision model receives a prompt requiring structured evaluation across:
     1. Image Category & Format (Flowchart, UI screenshot, Chart, etc.).
     2. Exact Titles & Headings.
     3. Visual Scene & Spatial Relationships (panels, arrows, color coding).
     4. Data Points & Values (percentages, cell entries, axis numbers).
     5. Detailed Contextual Meaning.
3. **Combined Context Injection:**
   The OCR text and Vision analysis are merged into a clean context block:
   ```
   [Direct Attached Image: architecture.png]
   ### Visual Understanding & Description:
   The image displays a high-level software architecture diagram with three tiers...
   ### Extracted Visible Text (OCR):
   API Gateway | User Service | Database
   ```
   This text block is injected into the model's system prompt, enabling the LLM to answer detailed questions about what the image represents with high accuracy.


---

## Section 9: LLM and Prompt Engineering

### What is an LLM?
A **Large Language Model (LLM)** is a deep neural network trained on vast text corpora to understand grammar, reasoning, context, and domain concepts. Given a sequence of tokens (words, sub-words, or characters), the model predicts the most mathematically and semantically appropriate continuation.

### Configured LLM Provider: Groq Cloud API
SmartBot AI connects to the **Groq Cloud API** via the official Python SDK (`groq`).
- **Why Groq?** Traditional GPU cloud providers (AWS, Azure) take several seconds to stream tokens for a 20B parameter model. Groq utilizes proprietary **Language Processing Units (LPUs)** designed specifically for deterministic, high-throughput transformer inference. It delivers responses at speeds exceeding 200+ tokens per second.
- **Model In Use:** `openai/gpt-oss-20b` (conversational text synthesis) and `qwen/qwen3.8-27b` (multimodal vision processing).
- **Client Initialization (`llm.py`, lines 10–18):**
  ```python
  API_KEY = os.getenv("GROQ_API_KEY")
  if not API_KEY:
      raise ValueError("GROQ_API_KEY not found in .env file")
  client = Groq(api_key=API_KEY)
  ```

### System Prompt Architecture
The system prompt is the master set of behavioral instructions that governs how the LLM evaluates information, formats outputs, and handles edge cases. In SmartBot AI, the `SYSTEM_PROMPT` in `llm.py` defines the following core principles:

1. **Context Grounding Rules:**
   - When user documents or image descriptions are provided, answers must be strictly grounded in those passages.
   - Natural citations must be provided when referencing documents.
2. **Vision & Multimodal Image Rules:**
   - If image analysis blocks (OCR or Vision scene descriptions) are present, the model must explain what the image communicates, describe its elements, and answer questions without claiming it cannot see the image.
3. **General Knowledge Fallback:**
   - If no documents are uploaded, or if the question is general (e.g., Python algorithms, history, drafting an email), the model answers from general intelligence. It is explicitly forbidden from refusing simple or general questions.
4. **Strict Output Formatting Rules:**
   - **Markdown Headings:** Uses `##` for main titles, `###` for sections, and `####` for subsections.
   - **Bold Highlights:** Uses `**bold text**` for key terminology, important dates, and critical variables.
   - **Markdown Tables:** When comparing items, presenting specifications, or displaying numbers, the model must output clean Markdown tables with centered bold headers (`| :---: |`) and blank lines before and after the table to guarantee clean HTML rendering.
   - **Code Blocks:** Code snippets must use standard Markdown fences with language identifiers (e.g. ```` ```python ````) followed by concise explanations.
   - **Conciseness:** Raw unformatted text and filler explanations are forbidden.

### Context Building & Assembly (`chat.py`, lines 215–252)
When generating a reply, the backend dynamically constructs a layered list of messages:
1. `SYSTEM_PROMPT` (the master persona and formatting instructions).
2. `system` message containing:
   - Direct image understanding blocks from current chat attachments.
   - Retrieved document chunks from ChromaDB (with filename and page number headers).
3. Conversational history: The last 10 messages from the database (`Message.query.filter_by(conversation_id=...).limit(10)`).
4. The latest user message.

```python
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=history_for_model,
    temperature=0.7,
    max_tokens=1000,
)
```

---

## Section 10: Database and Data Management

SmartBot AI uses a dual-database architecture:
1. **Relational Database (SQLAlchemy):** Manages users, sessions, chats, messages, and document records.
2. **Vector Database (ChromaDB):** Manages high-dimensional semantic embeddings of document text chunks.

### Relational Database Schema

```
+-----------------------------------+
|               USER                |
+-----------------------------------+
| id            : INTEGER (PK)      |
| username      : VARCHAR(80) (UQ)  |
| email         : VARCHAR(120) (UQ) |
| password_hash : VARCHAR(255)      |
| created_at    : DATETIME          |
+-----------------------------------+
          | 1             | 1
          |               |
          | N             | N
          v               v
+-----------------------+ +-----------------------------------+
|     CONVERSATION      | |             DOCUMENT              |
+-----------------------+ +-----------------------------------+
| id         : INT (PK) | | id            : INTEGER (PK)      |
| user_id    : INT (FK) | | user_id       : INTEGER (FK)      |
| title      : VARCHAR  | | filename      : VARCHAR(255)      |
| created_at : DATETIME | | uploaded_at   : DATETIME          |
+-----------------------+ | file_path     : VARCHAR(500)      |
          | 1             | file_size     : INTEGER           |
          |               | file_hash     : VARCHAR(64)       |
          | N             | file_type     : VARCHAR(50)       |
          v               | page_count    : INTEGER           |
+-----------------------+ | chunk_count   : INTEGER           |
|        MESSAGE        | | status        : VARCHAR(50)       |
+-----------------------+ | status_message: VARCHAR(255)      |
| id         : INT (PK) | | error_message : TEXT              |
| convo_id   : INT (FK) | +-----------------------------------+
| role       : VARCHAR  |
| content    : TEXT     |
| attachments: TEXT     |  <-- JSON: [{"filename": "...", "url": "..."}]
| created_at : DATETIME |
+-----------------------+
```

### Table Relationships and Cascade Behaviors
- **`User` -> `Conversation`:** One-to-many relationship. If a user account is deleted, all associated conversation records are cascade-deleted (`cascade="all, delete-orphan"`).
- **`User` -> `Document`:** One-to-many relationship. Deleting a user cleans up all knowledge-base documents.
- **`Conversation` -> `Message`:** One-to-many relationship ordered chronologically by `created_at`. Deleting a conversation thread purges all associated message rows automatically.
- **`Message.attachments`:** Stored as serialized JSON text. When messages are loaded in `chat.py`, `json.loads(m.attachments)` deserializes the relative file URLs and serves them back to the frontend.

### Non-Destructive Migrations (`init_db_schema`)
Located in `models.py` (lines 107–141), this utility inspects the existing tables using SQLAlchemy's `Inspector`. If newly introduced columns (such as `attachments` on the message table or `status` on the document table) are absent, it executes direct SQL `ALTER TABLE` commands. This allows schema upgrades without wiping existing databases or losing data.

---

## Section 11: Important Code Explanation

### 1. `app.py`
- **Purpose:** Central application setup and entry point.
- **Key Function:** `create_app()`:
  - Loads `.env`.
  - Initializes `Config`.
  - Creates the upload directories (`instance/uploads`, etc.).
  - Binds extensions (`db.init_app(app)`, `login_manager.init_app(app)`).
  - Registers Blueprints (`auth_bp`, `chat_bp`, `rag_bp`).
  - Sets user loader: `db.session.get(User, int(user_id))`.
  - Runs `init_db_schema(app)`.
- **Execution:** When launched as main (`python app.py`), starts Flask on the host `0.0.0.0` at port 5000.

### 2. `config.py`
- **Purpose:** Configuration management.
- **Key Class:** `Config`:
  - `SECRET_KEY`: Signs user session cookies.
  - `SQLALCHEMY_DATABASE_URI`: Automatically handles PostgreSQL (`postgresql://`) on cloud hosts and falls back to local SQLite (`sqlite:///chatbot.db`).
  - `MAX_CONTENT_LENGTH`: Restricts request payloads to 100MB.

### 3. `auth.py`
- **Purpose:** User registration, login, and logout.
- **Key Routes:**
  - `register()`: Validates inputs, creates new `User`, hashes password with `set_password()`, commits to database.
  - `login()`: Validates credentials with `check_password()`, logs user in via `login_user()`, redirects to chat interface.
  - `logout()`: Clears session cookie via `logout_user()`.

### 4. `models.py`
- **Purpose:** ORM models and schema migration.
- **Key Classes:** `User`, `Conversation`, `Message`, `Document`.
- **Key Function:** `init_db_schema(app)`: Uses `db.inspect` to safely add new columns without dropping tables.

### 5. `document_processor.py`
- **Purpose:** Multimodal parsing, OCR, and text chunking.
- **Key Functions:**
  - `clean_text(text)`: Normalizes whitespace, fixes OCR zero-to-O mistakes, and cleans text.
  - `get_ocr_engine()`: Singleton instance of `RapidOCR`.
  - `ocr_image(image_input)`: Runs OCR and returns ordered text lines.
  - `_extract_pdf(file_path)`: Uses `pypdfium2` to parse text and invokes OCR on scanned pages with minimal text.
  - `_extract_docx(file_path)`: Uses `python-docx` to extract body text and convert tables to Markdown.
  - `_extract_pptx(file_path)`: Uses `python-pptx` to parse slide shapes, tables, and presenter notes.
  - `analyze_image_with_vision(pil_image, filename)`: Base64-encodes the image, resizes if over 1600px, and queries Groq's `qwen/qwen3.8-27b` for detailed scene, chart, and diagram analysis.
  - `chunk_document_pages(pages, filename)`: Generates 1000-character chunks with 200-character overlap while tracking page numbers.

### 6. `vector_store.py`
- **Purpose:** ChromaDB vector database interface and hybrid retrieval.
- **Key Functions:**
  - `get_embedding_function()`: Loads `ONNXMiniLM_L6_V2` locally (384-dim).
  - `detect_target_page(query)`: Regex pattern matching for page-specific requests.
  - `detect_image_intent(query)`: Regex pattern matching for visual requests.
  - `index_document(user_id, document_id, filename, chunks)`: Writes chunk vectors, text, and metadata to Chroma in batches of 64.
  - `delete_document(user_id, document_id)`: Removes vectors by document ID.
  - `search(user_id, query, top_k=6, max_distance=0.92)`: Executes hybrid retrieval (page-intent + image-intent + semantic search), returning top deduplicated chunks.

### 7. `rag.py`
- **Purpose:** Document upload, background worker, status polling, and sidebar document management.
- **Key Functions:**
  - `_background_process_document(app, user_id, document_id, file_path, filename)`: Background thread worker that executes parsing, chunking, and embedding.
  - `upload_document()`: Validates file, saves in 64KB chunks up to 100MB, checks SHA-256 duplicate, creates database record, spawns thread, returns `202 Accepted`.
  - `get_document_status(doc_id)`: Returns current status, stage progress, and chunk count.
  - `list_documents()`: Returns user documents, filtering out standalone images so only documents show in the sidebar.
  - `delete_document(doc_id)`: Deletes vectors, physical file, and database record.

### 8. `chat.py`
- **Purpose:** Chat handling, attachment storage, and conversation management.
- **Key Functions:**
  - `make_title(text)`: Generates a short title (max 40 chars) from the user's first prompt.
  - `get_attachment(filename)`: Serves saved image files securely from `instance/attachments/`.
  - `chat()`: Handles `POST /chat`. Accepts JSON or multipart image uploads. Analyzes images, queries RAG, builds prompt, calls Groq LLM, saves user and assistant messages, and returns response.

### 9. `llm.py`
- **Purpose:** LLM client and system prompts.
- **Key Objects:**
  - `SYSTEM_PROMPT`: Instructions for grounding, image explanation, fallback answering, and Markdown table/code formatting.
  - `generate_reply(messages)`: Calls `client.chat.completions.create()` using `openai/gpt-oss-20b`.

---

## Section 12: API and Backend Workflow

All application endpoints are structured as RESTful routes:

| Route Path | Method | Auth Required | Request Payload | Response Output | Description |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `/` | `GET` | Yes | None | HTML (`index.html`) | Renders the primary chat interface. |
| `/register` | `GET/POST` | No | Form: `username`, `email`, `password` | HTML or Redirect (`/login`) | Creates a new user account. |
| `/login` | `GET/POST` | No | Form: `username`, `password` | HTML or Redirect (`/`) | Authenticates credentials and sets session cookie. |
| `/logout` | `GET` | Yes | None | Redirect (`/login`) | Terminates user session. |
| `/conversations` | `GET` | Yes | None | JSON: `[{id, title, created_at}]` | Returns list of user's past chats for the sidebar. |
| `/conversations/<id>` | `GET` | Yes | None | JSON: `{id, title, messages: [{role, content, attachments}]}` | Fetches message history for a specific conversation. |
| `/conversations/<id>` | `DELETE` | Yes | None | JSON: `{"status": "ok"}` | Deletes a conversation thread and its messages. |
| `/documents` | `GET` | Yes | None | JSON: `[{id, filename, file_type, status, chunk_count, page_count}]` | Returns user's uploaded documents (excludes standalone images). |
| `/documents/upload` | `POST` | Yes | Multipart: `file` | JSON: `{id, filename, status: "processing"}` (`202 Accepted`) | Uploads a document and begins background indexing. |
| `/documents/<id>/status` | `GET` | Yes | None | JSON: `{id, status, status_message, chunk_count, page_count}` | Polls processing progress of an uploaded document. |
| `/documents/<id>` | `DELETE` | Yes | None | JSON: `{"status": "ok"}` | Purges document from disk, vector store, and database. |
| `/chat` | `POST` | Yes | JSON (`{message, conversation_id}`) OR Multipart (`message`, `images`) | JSON: `{response, conversation_id, title, attachments}` | Processes question, executes RAG, and generates AI answer. |
| `/attachments/<file>` | `GET` | Yes | None | Binary Image File | Serves uploaded chat image attachments. |

---

## Section 13: Frontend and User Interface Workflow

The frontend is implemented in Vanilla JavaScript (`static/js/script.js`) and CSS (`static/css/style.css`), providing a clean, responsive single-page experience.

### 1. Left Sidebar
- **Brand Header:** SmartBot AI logo with an active status dot.
- **New Chat Button:** Resets `currentConversationId = null`, clears the chat window, and displays the empty state placeholder.
- **CHAT HISTORY Section:** Displays past conversation titles. Clicking an item loads that thread's messages via `GET /conversations/<id>`. Hovering displays a trash icon to delete the chat.
- **MY DOCUMENTS Section:** Displays indexed documents (PDF, DOCX, PPTX). Shows file icons and filenames. Long names are truncated cleanly with tooltips. Clicking the trash icon deletes the document from the knowledge base after user confirmation.
- **Sidebar Footer:** Displays logged-in username and a one-click **Log out** link.

### 2. Main Chat Area
- **Header:** Features a sidebar toggle button (hamburger icon) on the left and a Light/Dark theme toggle on the right. Keeps the header clean without cluttering conversation titles.
- **Message Stream:**
  - **User Messages:** Right-aligned bubbles in accent colors (`#1e293b` light / `#2563eb` dark). If images were attached, small clickable thumbnails appear inside the bubble.
  - **Bot Messages:** Left-aligned surface cards. Renders structured Markdown with headers, bold highlights, bullet points, and clean tables.
  - **Typing Indicator:** Displays a three-dot pulsing animation while awaiting server response.

### 3. Markdown Table Rendering
- When the LLM outputs Markdown tables, `preprocessMarkdown()` cleans double-pipe formatting and ensures blank line separation.
- `renderBotMessageHtml()` wraps every `<table>` inside a responsive `<div class="table-container">`. This enables smooth horizontal scrolling on smaller screens without breaking layout.
- Headers are centered and bold with alternate row shading and hover highlights.

### 4. Code Blocks with Instant Copy
- `renderBotMessageHtml()` inspects `<pre><code>` elements and injects a clean header bar showing the detected language (e.g. `PYTHON`, `JAVASCRIPT`) and an SVG **Copy** button.
- Clicking the button writes the snippet to the user's clipboard via `navigator.clipboard.writeText()` and temporarily changes the button to a green checkmark saying *"Copied!"*.

### 5. Input Bar & Image Preview
- **ChatGPT-Style Preview Row (`#image-preview-row`):** Sits directly above the input textarea. When images are selected or pasted, small 64x64 preview cards appear with a circular remove button (×).
- **Upload Progress Chips (`#attached-files-row`):** When documents are uploading, progress chips show animated spinners and stage labels (*"Extracting..."*, *"OCR scan..."*, *"Ready"*).
- **Auto-Expanding Textarea:** Dynamically adjusts its height based on input content up to 120px. Pressing Enter sends the message; Shift+Enter creates a new line.

---

## Section 14: Error Handling, Security and Performance

### Security Features
1. **Password Hashing:** Passwords are never stored in plain text. Werkzeug's `generate_password_hash` uses strong salt-based hashing (`scrypt` / `pbkdf2:sha256`).
2. **Session Security:** Session cookies are signed with a server-side `SECRET_KEY` preventing tampering. Unauthenticated requests to protected endpoints return 401 or redirect to `/login`.
3. **Data Isolation:** Every database query filters by `user_id = current_user.id`. Chroma collections are partitioned per user (`user_{user_id}_docs_v2`). User A cannot retrieve User B's documents or chats.
4. **Filename Sanitization:** Uploaded files pass through `secure_filename()` to prevent path traversal attacks (e.g. `../../etc/passwd`).
5. **XSS Protection:** All bot-generated HTML passes through `DOMPurify.sanitize()` before being inserted into the DOM.
6. **API Key Safety:** `GROQ_API_KEY` is loaded strictly from `.env` in the backend and is never exposed to client-side scripts.

### Performance Optimizations
1. **Local ONNX Embeddings:** `ONNXMiniLM_L6_V2` runs locally on the CPU without network overhead or third-party embedding API costs.
2. **Batch Ingestion:** Document vectors are embedded and added to Chroma in batches of 64 chunks, minimizing database I/O.
3. **Streaming File Uploads:** Uploaded files are streamed in 64KB blocks, keeping server RAM usage low even on large 100MB documents.
4. **Asynchronous Background Processing:** Heavy document parsing and OCR tasks run in separate background threads, allowing endpoints to return immediate `202 Accepted` responses.
5. **SHA-256 Duplicate Detection:** Files are hashed on upload. If a file was already indexed, re-indexing is skipped, saving compute and storage.
6. **Ultra-Fast LLM Inference:** Groq LPUs deliver sub-second response latency.


---

## Section 15: Complete Workflow Diagrams

### Diagram 1: Overall Application Architecture
```mermaid
flowchart TD
    User["User Web Browser"]
    
    subgraph Frontend["Frontend Tier (HTML5 / CSS3 / Vanilla JS)"]
        UI["Chat Interface (index.html)"]
        Preview["Image Preview Row"]
        History["Chat History & My Documents Sidebar"]
        Parser["Marked.js Markdown & DOMPurify"]
    end
    
    subgraph Backend["Flask Application Server (app.py)"]
        AuthBP["Auth Blueprint (auth.py)"]
        ChatBP["Chat Blueprint (chat.py)"]
        RagBP["RAG Blueprint (rag.py)"]
        Config["Config & Extensions (config.py / extensions.py)"]
    end
    
    subgraph Engines["Processing Engines"]
        DocProc["Document Processor (document_processor.py)"]
        RapidOCR["RapidOCR (Local ONNX Runtime)"]
        VecStore["Vector Store (vector_store.py)"]
        EmbedModel["ONNX MiniLM-L6-v2 Embeddings"]
    end
    
    subgraph Storage["Storage & Database Tier"]
        SQLDB[("SQLite / PostgreSQL (models.py)")]
        Chroma[("ChromaDB Vector Store (instance/vector_store)")]
        DiskFiles["Local Filesystem (instance/uploads & attachments)"]
    end
    
    subgraph CloudAI["Groq LPU Acceleration Cloud"]
        GroqLLM["openai/gpt-oss-20b (Conversational LLM)"]
        GroqVision["qwen/qwen3.8-27b (Multimodal Vision)"]
    end
    
    User --> UI
    UI --> Preview
    UI --> History
    UI --> Parser
    
    UI -->|HTTP REST / JSON / Multipart| Backend
    AuthBP --> SQLDB
    ChatBP --> SQLDB
    ChatBP --> DiskFiles
    ChatBP --> DocProc
    ChatBP --> VecStore
    ChatBP --> GroqLLM
    
    RagBP --> SQLDB
    RagBP --> DiskFiles
    RagBP --> DocProc
    DocProc --> RapidOCR
    DocProc --> GroqVision
    DocProc --> VecStore
    VecStore --> EmbedModel
    VecStore --> Chroma
```

---

### Diagram 2: Application Startup Workflow
```mermaid
flowchart TD
    Start(["Execute: python app.py"]) --> LoadEnv["Load environment variables from .env"]
    LoadEnv --> CreateApp["Execute create_app() factory"]
    CreateApp --> LoadConfig["Load Config (DB URI, MAX_CONTENT_LENGTH, Secret Key)"]
    LoadConfig --> MakeDirs["Ensure instance/uploads, attachments, vector_store exist"]
    MakeDirs --> InitExt["Initialize SQLAlchemy (db) & LoginManager"]
    InitExt --> RegBP["Register Blueprints: auth_bp, chat_bp, rag_bp"]
    RegBP --> UserLoader["Register Flask-Login @login_manager.user_loader"]
    UserLoader --> RunMigrate["Execute init_db_schema() non-destructive migrations"]
    RunMigrate --> CheckCols{"Are required columns present?"}
    CheckCols -- No --> AddCols["Execute ALTER TABLE to add missing columns safely"]
    CheckCols -- Yes --> ServerListen["app.run(host='0.0.0.0', port=5000)"]
    AddCols --> ServerListen
    ServerListen --> Ready(["Server listening for incoming HTTP requests"])
```

---

### Diagram 3: PDF and Document Upload Workflow
```mermaid
flowchart TD
    UserSelect["User selects document (PDF, DOCX, PPTX, TXT, MD)"] --> ClientDetect{"Is it a document?"}
    ClientDetect -- Yes --> ShowChip["Display upload chip with spinner above input bar"]
    ShowChip --> PostUpload["POST /documents/upload (multipart/form-data)"]
    
    PostUpload --> ValidateExt{"Allowed extension?"}
    ValidateExt -- No --> RetErr["Return 400 Bad Request"]
    ValidateExt -- Yes --> StreamSave["Stream file to instance/uploads/ in 64KB blocks"]
    
    StreamSave --> HashCheck["Compute SHA-256 hash of file"]
    HashCheck --> IsDupe{"Already indexed for this user?"}
    IsDupe -- Yes --> RetDupe["Return 200 OK (Duplicate notice)"]
    IsDupe -- No --> CreateDocRow["Insert Document row in SQLite with status='processing'"]
    
    CreateDocRow --> SpawnThread["Spawn background thread: _background_process_document"]
    SpawnThread --> Ret202["Return 202 Accepted to browser immediately"]
    
    Ret202 --> ClientPoll["Client polls GET /documents/<id>/status every 1.5s"]
    
    subgraph BackgroundThread["Asynchronous Background Worker Thread"]
        ExtractPages["Extract pages (pypdfium2 / docx / pptx)"]
        CheckScan{"Are pages scanned images?"}
        CheckScan -- Yes --> RunOCR["Execute RapidOCR on rendered page images"]
        CheckScan -- No --> Normalize["Clean & normalize extracted text"]
        RunOCR --> Normalize
        Normalize --> MakeChunks["Generate chunks (~1000 chars, 200 overlap, page metadata)"]
        MakeChunks --> BatchEmbed["Batch embed chunks with ONNX all-MiniLM-L6-v2"]
        BatchEmbed --> SaveChroma["Insert vectors into user ChromaDB collection"]
        SaveChroma --> SetComplete["Update Document status='completed' in database"]
    end
    
    SpawnThread -.-> BackgroundThread
    ClientPoll --> PollCheck{"status == 'completed'?"}
    PollCheck -- No --> UpdateProgress["Update chip label (e.g. 'Extracting...', 'OCR scan...')"]
    UpdateProgress --> ClientPoll
    PollCheck -- Yes --> MarkReady["Mark chip 'Ready' & refresh 'MY DOCUMENTS' sidebar"]
```

---

### Diagram 4: Image Upload and Multimodal Processing Workflow
```mermaid
flowchart TD
    UserAction["User attaches image (picker or Ctrl+V paste)"] --> ClientTypeCheck{"Is file an image?"}
    ClientTypeCheck -- Yes --> MakeBlob["URL.createObjectURL(file) creates local blob"]
    MakeBlob --> AddPending["Add to pendingImages array in script.js"]
    AddPending --> RenderPreview["Render .image-preview-card with thumb & circular (x) button"]
    
    RenderPreview --> UserSends["User types query and clicks Send (or presses Enter)"]
    UserSends --> ClearPreview["Clear preview cards & pendingImages array"]
    ClearPreview --> ShowUserBubble["Display user message bubble with image thumbnail"]
    ShowUserBubble --> SendMultipart["POST /chat with FormData (message + images)"]
    
    SendMultipart --> SaveAttach["Save image to instance/attachments/ with user timestamp"]
    SaveAttach --> RecordMsg["Save user Message in DB with JSON attachments"]
    
    SaveAttach --> DualEngine["Invoke extract_document() on image"]
    
    subgraph DualProcessing["Dual Vision AI & OCR Pipeline"]
        RunLocalOCR["RapidOCR extracts verbatim visible text & numbers"]
        RunGroqVision["Groq Vision (qwen/qwen3.8-27b) evaluates scene, charts, layout"]
        MergeVisual["Combine into structured image understanding context block"]
    end
    
    DualEngine --> DualProcessing
    DualProcessing --> InjectPrompt["Inject visual block into system context for LLM"]
    InjectPrompt --> QueryLLM["Groq openai/gpt-oss-20b generates detailed explanation"]
    QueryLLM --> SaveBotMsg["Save assistant Message in database"]
    SaveBotMsg --> ReturnClient["Return JSON response & attachment URLs to client"]
    ReturnClient --> RenderBotBubble["Render formatted Markdown response in chat stream"]
```

---

### Diagram 5: RAG Question-Answering Workflow
```mermaid
flowchart TD
    Q["User submits question in chat"] --> CheckImages{"Did user attach images to this message?"}
    CheckImages -- Yes --> ProcessAttach["Extract Vision AI description + OCR from attached image"]
    CheckImages -- No --> RunRAG["Query vector_store.search(user_id, query)"]
    ProcessAttach --> RunRAG
    
    subgraph HybridSearch["Hybrid Semantic Retrieval Engine"]
        CheckPageIntent{"Page intent detected? (e.g. 'page 3')"}
        CheckPageIntent -- Yes --> ExactPage["Query Chroma where page_number == target_page (dist: 0.05)"]
        CheckPageIntent -- No --> CheckImgIntent{"Image intent detected? (e.g. 'chart', 'diagram')"}
        ExactPage --> CheckImgIntent
        CheckImgIntent -- Yes --> ImgPriority["Query Chroma where is_image == 1 with priority boost"]
        CheckImgIntent -- No --> NeuralSearch["Dense Cosine Semantic Search (MiniLM-L6-v2)"]
        ImgPriority --> NeuralSearch
        NeuralSearch --> FilterCutoff["Filter chunks where cosine distance > 0.92"]
        FilterCutoff --> DedupeSort["Deduplicate content & sort by relevance distance ascending"]
    end
    
    RunRAG --> HybridSearch
    HybridSearch --> TopChunks["Return Top 6 relevant document chunks"]
    
    TopChunks --> AttachFilter{"Are message images attached?"}
    AttachFilter -- Yes --> StrictFilter["Filter document chunks to high confidence only (dist <= 0.70)"]
    AttachFilter -- No --> BuildContext["Assemble context sections"]
    StrictFilter --> BuildContext
    
    BuildContext --> AssemblePrompt["Assemble SYSTEM_PROMPT + Context + Recent 10 Messages + Query"]
    AssemblePrompt --> GroqCall["Call Groq API (openai/gpt-oss-20b, temp=0.7)"]
    GroqCall --> Synthesis["LLM synthesizes grounded answer with bold terms & Markdown tables"]
    Synthesis --> DBSave["Save user and assistant messages in SQLite/Postgres"]
    DBSave --> HTTPResp["Return JSON response to browser"]
```

---

### Diagram 6: Database and Conversation Management Workflow
```mermaid
flowchart TD
    UserAuth["Authenticated User (user_id)"] --> NewChatAction["Clicks 'New Chat' button in sidebar"]
    NewChatAction --> ResetState["Reset currentConversationId = null in script.js"]
    ResetState --> ShowEmpty["Display empty state placeholder in chat window"]
    
    ShowEmpty --> SendFirst["User sends first message in new chat"]
    SendFirst --> CreateConvo["Create Conversation(user_id=user.id) in database"]
    CreateConvo --> AutoTitle["Generate short title via make_title(text) (max 40 chars)"]
    AutoTitle --> SaveConvo["Commit Conversation row with title and timestamp"]
    
    SaveConvo --> SaveUserMsg["Insert Message(conversation_id, role='user', content, attachments)"]
    SaveUserMsg --> RunAI["Generate AI response"]
    RunAI --> SaveBotMsg["Insert Message(conversation_id, role='assistant', content)"]
    
    SaveBotMsg --> ReturnPayload["Return conversation_id and title to browser"]
    ReturnPayload --> RefreshSidebar["Fetch GET /conversations and render in CHAT HISTORY sidebar"]
    
    RefreshSidebar --> UserClicksPast["User clicks past chat in sidebar"]
    UserClicksPast --> FetchConvo["GET /conversations/<id>"]
    FetchConvo --> RenderHistory["Clear chat window & render past message bubbles with attachments"]
```

---

### Diagram 7: Frontend-to-Backend Communication Sequence
```mermaid
sequenceDiagram
    autonumber
    actor User as User
    participant Browser as Browser (script.js)
    participant Flask as Flask Server (chat.py / rag.py)
    participant DB as SQLite / ChromaDB
    participant Groq as Groq LPU Cloud

    User->>Browser: Types message & attaches image
    Browser->>Browser: Previews thumbnail above input bar
    User->>Browser: Clicks Send
    Browser->>Flask: POST /chat (FormData: message + image)
    Flask->>Flask: Save image to instance/attachments/
    Flask->>Groq: Query Vision AI (qwen/qwen3.8-27b)
    Groq-->>Flask: Return visual scene & OCR text
    Flask->>DB: Query relevant document vectors (MiniLM-L6-v2)
    DB-->>Flask: Return top 6 document passages
    Flask->>Flask: Construct prompt (System + Context + History)
    Flask->>Groq: Generate completion (openai/gpt-oss-20b)
    Groq-->>Flask: Return grounded answer text
    Flask->>DB: Save Message rows (user + assistant)
    Flask-->>Browser: HTTP 200 OK (response, conversation_id, attachments)
    Browser->>Browser: Marked.js parses Markdown & DOMPurify sanitizes
    Browser->>User: Displays formatted bubble with tables & code copy buttons
```

---

## Section 16: Important Concepts to Learn

### Beginner Concepts

#### 1. What is an API (Application Programming Interface)?
- **Definition:** A standardized bridge that allows two software programs to communicate.
- **Why We Use It:** Instead of building a 20-billion parameter neural network locally, our Flask backend calls the Groq Cloud API over HTTP to generate text.
- **Real-World Analogy:** Like a waiter in a restaurant who takes your order from the table to the kitchen and brings back your prepared meal.
- **In This Project:** Used in `llm.py` via `client.chat.completions.create()`.

#### 2. What is an ORM (Object-Relational Mapping)?
- **Definition:** A library that lets you query and manipulate a relational database using object-oriented code instead of writing raw SQL strings.
- **Why We Use It:** Eliminates syntax errors in SQL strings, prevents SQL injection, and makes swapping databases (e.g. SQLite to PostgreSQL) effortless.
- **Real-World Analogy:** A universal translator that lets you speak English to someone who only understands French.
- **In This Project:** `SQLAlchemy` in `models.py` maps Python classes (`User`, `Conversation`, `Message`, `Document`) to SQL tables.

#### 3. What is Client-Side vs. Server-Side Execution?
- **Definition:** Client-side runs in the user's web browser (HTML, CSS, JavaScript). Server-side runs on the host machine (Python, Flask, databases).
- **Why We Use It:** Security-critical tasks (verifying passwords, storing private files, calling Groq with secret API keys) happen server-side. Fast interactive rendering (image previews, Markdown rendering, theme switching) happens client-side.
- **In This Project:** `static/js/script.js` runs in the browser; `app.py`, `chat.py`, and `rag.py` execute on the server.

---

### Intermediate Concepts

#### 4. What is Optical Character Recognition (OCR)?
- **Definition:** Computer vision technology that identifies letter shapes inside images or scanned pages and translates them into machine-readable digital text strings.
- **Why We Use It:** Scanned PDF contracts, photographed receipts, and presentation slides contain text trapped inside pixel matrices that standard text parsers cannot read.
- **Real-World Analogy:** Reading text from a printed photograph using your eyes rather than selecting text from a Word document on your computer.
- **In This Project:** `RapidOCR` runs locally via ONNX in `document_processor.py` (`ocr_image`), converting scanned PDF pages and graphic files into searchable text.

#### 5. What are Dense Vector Embeddings?
- **Definition:** High-dimensional arrays of numerical values that capture the semantic, contextual meaning of a sentence or paragraph.
- **Why We Use It:** Allows machines to measure mathematical similarity between different sentences based on meaning rather than identical spelling.
- **Real-World Analogy:** A GPS coordinate in a multi-dimensional map of human language where words about finance cluster in one region and words about medicine cluster in another.
- **In This Project:** `all-MiniLM-L6-v2` generates 384-dimensional floating-point vectors for every chunk and search query in `vector_store.py`.

#### 6. What is Cosine Similarity and Cosine Distance?
- **Definition:** A metric that measures the cosine of the angle between two multi-dimensional vectors. Cosine distance is calculated as:
  $$\text{Cosine Distance} = 1 - \text{Cosine Similarity}$$
- **Why We Use It:** Normalizes vector length, ensuring that short queries and long document passages can be compared fairly based strictly on conceptual direction.
- **Values:**
  - `0.0`: The meanings are identical.
  - `1.0`: The meanings are completely orthogonal (unrelated).
- **In This Project:** ChromaDB uses `hnsw:space: "cosine"`. In `vector_store.py`, any retrieved chunk with a distance greater than `0.92` is discarded as irrelevant.

---

### Advanced Concepts

#### 7. What is Multimodal AI?
- **Definition:** Machine learning architectures capable of processing, understanding, and synthesizing information across multiple sensory data modalities simultaneously (e.g. text and vision).
- **Why We Use It:** Pure text OCR tells you *what words exist*, but it cannot tell you *what a diagram means*, how arrows connect flowchart boxes, or what trend a line chart displays.
- **In This Project:** Groq's `qwen/qwen3.8-27b` multimodal vision model analyzes uploaded images, screenshots, and diagrams, extracting structural and spatial meaning alongside OCR text.

#### 8. What is Asynchronous Background Threading?
- **Definition:** Running heavy computational tasks in a separate execution thread detached from the primary web request-response cycle.
- **Why We Use It:** Processing a 50-page scanned PDF with OCR can take 15–30 seconds. If executed synchronously inside a web route, the browser request would time out with a `504 Gateway Timeout`.
- **In This Project:** Implemented in `rag.py` using Python's `threading.Thread(target=_background_process_document, daemon=True)`. The web server responds immediately with `202 Accepted`, and the client polls for status updates.

#### 9. What is Hybrid & Intent-Aware Retrieval?
- **Definition:** A retrieval architecture that blends multiple search mechanisms—such as deterministic metadata matching, pattern detection, and neural vector search—rather than relying on a single algorithm.
- **Why We Use It:** Pure vector search struggles with explicit queries like *"What is on page 3?"* because the words "page 3" do not carry deep semantic meaning. Hybrid retrieval intercepts page and image queries and applies priority boosting.
- **In This Project:** Implemented in `vector_store.py` (`detect_target_page`, `detect_image_intent`, and `search`).

---

## Section 17: Project Interview Preparation

### Top Technical Interview Questions & Answers

#### Q1: Can you explain the high-level architecture of your project?
**Answer:**
"SmartBot AI is an enterprise-grade multimodal RAG application built using Flask, ChromaDB, and Groq's LPU inference cloud. The architecture consists of four primary tiers:
1. **Frontend:** A responsive single-page interface using HTML5, CSS custom properties for Light/Dark themes, Vanilla JavaScript, and Marked.js with DOMPurify for secure Markdown rendering.
2. **Backend:** A modular Flask application using Blueprints for authentication, chat, and document RAG.
3. **Storage Tier:** A dual-database design utilizing SQLAlchemy (SQLite locally, PostgreSQL in production) for relational user, chat, and message metadata, combined with ChromaDB for local neural vector storage.
4. **AI & Processing Engine:** An ingestion pipeline using `pypdfium2` and local `RapidOCR` for document extraction, `all-MiniLM-L6-v2` for 384-dimensional dense embeddings, and Groq's `openai/gpt-oss-20b` and `qwen/qwen3.8-27b` models for ultra-low latency text and vision processing."

#### Q2: What is RAG, and why did you choose it over fine-tuning a model?
**Answer:**
"RAG stands for Retrieval-Augmented Generation. Instead of modifying the weights of a neural network through fine-tuning, RAG dynamically searches an external knowledge base for relevant passages and injects them into the prompt context at inference time.
I chose RAG because:
- **Zero Training Cost:** Uploading or updating documents takes seconds and costs nothing in model training.
- **Hallucination Prevention:** The LLM is instructed to answer strictly based on retrieved document excerpts.
- **Data Privacy:** Company documents stay in a private local vector database rather than being shared with external training sets.
- **Source Attribution:** We can track and cite exact page numbers and document filenames."

#### Q3: How do you handle large files and scanned documents without blocking the web server?
**Answer:**
"We implement a three-tier optimization:
1. **Streaming Uploads:** In `rag.py`, files up to 100MB are streamed to disk in 64KB blocks, avoiding memory bloat.
2. **Background Threading:** Processing is offloaded to a background worker thread (`_background_process_document`) using Python's `threading` library. The upload route returns an immediate HTTP `202 Accepted` response with the document ID, and the client polls the status every 1.5 seconds.
3. **Scanned Page OCR:** In `document_processor.py`, we use `pypdfium2` to parse pages. If a page has fewer than 40 characters of selectable text, it renders a high-DPI image (scale 2.0) and executes `RapidOCR` with local ONNX runtime to extract text from images and scans."

#### Q4: How does your vector database work, and how do you ensure data isolation between users?
**Answer:**
"We use ChromaDB with local 384-dimensional `all-MiniLM-L6-v2` ONNX embeddings and cosine distance indexing.
To guarantee strict user isolation:
- ChromaDB collections are dynamically partitioned per user using versioned naming: `user_{user_id}_docs_v2`.
- When User A uploads a document, vectors are stored solely in User A's collection.
- When querying or deleting, the backend strictly scopes operations to `current_user.id`. User A can never search or view User B's documents."

#### Q5: How do you handle multimodal image uploads in the chat interface?
**Answer:**
"We implemented a ChatGPT-style image preview and processing workflow:
1. When a user selects or pastes an image (`.png`, `.jpg`, etc.) into the chat input, JavaScript detects the image format, creates a local blob URL, and renders a preview card with a circular remove button (×) above the input box.
2. On sending, the message and image are submitted via `multipart/form-data` to `POST /chat`.
3. The image is saved to `instance/attachments/`, and its path is recorded in the `Message` table as a JSON array.
4. The backend processes the image through a dual engine: `RapidOCR` extracts all visible text, while Groq's multimodal `qwen/qwen3.8-27b` analyzes the visual scene, diagram structure, and data points.
5. This analysis is injected into the prompt context, allowing the LLM to explain what the image represents and answer user questions accurately."

---

### How to Present This Project in an Interview

#### 2-Minute Elevator Pitch
> *"SmartBot AI is a multimodal, enterprise-grade Retrieval-Augmented Generation chatbot platform that I designed and built using Flask, ChromaDB, and Groq's LPU inference engine. 
> 
> The core problem it solves is that standard LLMs cannot access private company documents and often hallucinate when asked specific internal questions. At the same time, existing simple chatbots cannot process scanned PDFs or visual images.
> 
> My system allows users to upload multi-page PDFs, Word documents, PowerPoint presentations, and standalone images. In the background, it uses high-speed parsers and local ONNX-based RapidOCR to extract both digital and scanned text. It chunks the text into overlapping segments, generates 384-dimensional dense vector embeddings, and stores them in ChromaDB with complete user isolation.
> 
> For images, I built a ChatGPT-style preview tray with clipboard paste support and connected it to Groq's Qwen 27B Vision model to understand visual diagrams and charts. When a user asks a question, my hybrid retrieval engine detects page intents, prioritizes images, retrieves the top semantic chunks, and prompts Groq's 20B model to synthesize clean, Markdown-formatted answers with interactive tables and code blocks in sub-second latency.
> 
> It includes full user authentication, session security, and persistent chat history. In short, it turns complex company documents into accurate, interactive knowledge."*

#### 5-Minute Comprehensive Pitch
> *"I would love to walk you through SmartBot AI, a full-stack, multimodal Retrieval-Augmented Generation platform I engineered.
> 
> **The Problem:** Organizations deal with massive amounts of documentation across diverse formats—scanned PDF contracts, financial Word tables, PowerPoint decks, and architecture screenshots. Standard LLMs cannot access this private data, and fine-tuning models is expensive, slow, and risks leaking proprietary information.
> 
> **My Solution & Architecture:**
> I built a decoupled web application structured into four primary layers:
> 
> 1. **Client Tier:** A clean single-page web interface built with modern vanilla JavaScript and CSS variables for Light and Dark modes. I integrated Marked.js for fast Markdown compilation and DOMPurify to eliminate Cross-Site Scripting risks. I also engineered a ChatGPT-style image preview tray above the input box that supports multi-image previews, circular deletion, and direct clipboard pasting.
> 
> 2. **Application Tier:** Powered by Flask using the Application Factory pattern. I divided the backend into three modular Blueprints: `auth_bp` handles user registration and password hashing with Werkzeug; `chat_bp` manages real-time messaging, auto-generated chat titles, and image attachments; and `rag_bp` orchestrates document ingestion.
> 
> 3. **The Ingestion & RAG Pipeline:** When a user uploads a document up to 100MB, the file is streamed in 64KB blocks and verified with SHA-256 to prevent duplicate processing. Heavy parsing is offloaded to a background thread so the UI never freezes. I used `pypdfium2` for PDF rendering, `python-docx` for Word tables, and `python-pptx` for slides. If a page has minimal selectable text, the system renders a high-DPI image and runs local ONNX-based `RapidOCR`.
> 
> 4. **Vector Storage & Hybrid Retrieval:** Text is partitioned into sliding-window chunks of 1000 characters with 200-character overlap, preserving page metadata. We generate 384-dimensional embeddings using `all-MiniLM-L6-v2` running locally on the CPU, saving both cloud API costs and latency. In ChromaDB, each user gets an isolated collection.
> For retrieval, I developed an intent-aware hybrid search: if a user asks about 'page 3', regex extracts the page and retrieves those chunks with top priority. If they ask about a chart or diagram, image chunks receive a relevance boost. Cosine distance cutoffs at 0.92 ensure irrelevant chunks are filtered out.
> 
> 5. **Multimodal Vision & Inference:** When a user attaches an image directly to their chat message, Groq's multimodal `qwen/qwen3.8-27b` model analyzes the visual scene and layout, while RapidOCR extracts the text. Finally, Groq's `openai/gpt-oss-20b` synthesizes an accurate answer grounded strictly in the provided context, outputting formatted Markdown tables and code snippets with one-click copy buttons.
> 
> Through this architecture, the application delivers sub-second response times, zero hallucination on internal facts, and robust data privacy."*

---

## Section 18: Final Project Summary

### Technology Summary
- **Backend:** Python 3.10+, Flask 3.0+, Gunicorn, Flask-Login, Flask-SQLAlchemy, Werkzeug.
- **Database:** SQLite (local development) / PostgreSQL (production), ChromaDB (vector database).
- **Embeddings & OCR:** `all-MiniLM-L6-v2` (ONNX runtime, 384 dimensions), `rapidocr-onnxruntime`, `pypdfium2`, `python-docx`, `python-pptx`, `Pillow`.
- **LLM & Vision AI:** Groq LPU Cloud API (`openai/gpt-oss-20b` for text synthesis, `qwen/qwen3.8-27b` for multimodal vision).
- **Frontend:** HTML5, CSS3 (Light/Dark themes), Vanilla JavaScript, Marked.js, DOMPurify.

### Core Features
- Full support for PDF, DOCX, PPTX, TXT, MD, and image formats (PNG, JPG, WEBP, BMP, TIFF).
- Automatic OCR for scanned documents and image slides.
- ChatGPT-style image preview above the input box with clipboard paste support.
- Non-blocking asynchronous background document ingestion with live progress polling.
- Hybrid RAG retrieval combining page intent, image intent, and dense semantic search.
- User authentication, isolated user collections, and persistent conversation history.
- Clean response formatting with responsive Markdown tables and copyable code blocks.

### Key Source Files
- `app.py`: Application entry point and factory function.
- `models.py`: Relational schemas (`User`, `Conversation`, `Message`, `Document`) and migration logic.
- `rag.py`: Document upload streaming, background thread worker, status polling, and sidebar listing.
- `document_processor.py`: Text extraction, OCR, Vision AI, cleaning, and sliding-window chunking.
- `vector_store.py`: ChromaDB operations, ONNX embedding generation, and hybrid retrieval ranking.
- `chat.py`: Conversational routing, attachment storage, prompt assembly, and response generation.
- `llm.py`: Groq client initialization and master system prompts.
- `templates/index.html`: Main UI template.
- `static/css/style.css`: Master styling, themes, and responsive design.
- `static/js/script.js`: Master client-side controller and event handlers.

### Key Architectural Strengths
1. **Zero External Embedding Costs:** Uses local ONNX neural models instead of paid cloud embedding APIs.
2. **Sub-Second Latency:** Powered by Groq LPUs delivering 200+ tokens per second.
3. **Data Security & Privacy:** Document vectors remain local on disk; isolated by user ID.
4. **Resilient Multimodal Ingestion:** Gracefully extracts content from clean digital text, complex tables, scanned physical documents, and standalone screenshots.

### Future Improvement Recommendations
1. **Reranking Layer:** Adding a lightweight cross-encoder reranker (e.g. `bge-reranker-base`) after initial Chroma retrieval to further refine chunk ordering.
2. **Streaming Token Responses (Server-Sent Events / SSE):** Streaming tokens from Groq directly to the browser character-by-character for a real-time typing effect.
3. **Multi-Document Comparative RAG:** Allowing users to select specific subsets of documents from the sidebar to query concurrently.
4. **Full-Text BM25 Lexical Hybrid Index:** Combining Chroma's vector search with an inverted BM25 index for exact keyword matching (e.g., serial numbers, SKU codes).
