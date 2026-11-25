# SmartBot AI Chatbot

An AI-powered conversational assistant built with **Flask, SQLAlchemy, ChromaDB, and Large Language Models (LLMs)**. SmartBot provides secure authentication, persistent chat history, document-based question answering (RAG), and intelligent AI-generated responses through a ChatGPT-like interface.

---

# 🎥 Demo

### Video Walkthrough

🔗 **[Watch Demo Video](https://drive.google.com/file/d/1h_sK7gZdw6PGPjGOvqDDPM3AxMF2lVIL/view?usp=sharing)**

---

# 📸 Screenshots

### Login Page

![Login Page](assets/login-page.png)

### Chat Interface

![Chat Interface](assets/chat-interface.png)

### Document Upload & RAG Response

![RAG Response](assets/rag-response.png)

---

# 🚀 Features

## 🔐 User Authentication

* User Registration & Login
* Secure Session Management
* Personalized User Accounts
* Protected Routes with Flask-Login

## 💬 Chat Management

* Create and Manage Multiple Conversations
* Automatic Conversation Titles
* View Previous Chat History
* Delete Conversations
* Persistent User-Specific Chats

## 🧠 AI-Powered Responses

* Context-Aware Conversations
* Conversation Memory
* Interactive Chat Experience
* Groq LLM Integration

## 📚 Retrieval-Augmented Generation (RAG)

* Upload PDF, DOCX, TXT, and Markdown files directly from the chat interface
* Support for multiple file uploads
* Automatic document parsing and chunking
* Semantic search using ChromaDB vector database
* Retrieval of relevant document context during conversations
* Source citations displayed with AI-generated responses

## 💾 Persistent Storage

* Store conversations and messages in a database
* Retrieve chat history anytime
* User-specific conversation records

---

# ⚙️ System Workflow

1. User registers or logs in securely.
2. User creates or selects a conversation.
3. Optional documents are uploaded and processed.
4. Documents are chunked, embedded, and stored in ChromaDB.
5. User submits a query.
6. Relevant document chunks are retrieved through semantic search.
7. Retrieved context and conversation history are sent to the LLM.
8. AI generates a context-aware response.
9. Response and sources are displayed and stored in the database.

---

# 🛠️ Tech Stack

## Backend

* Python
* Flask
* REST APIs

## Database

* SQLAlchemy ORM
* SQLite / PostgreSQL

## Authentication

* Flask-Login

## AI & RAG

* Groq API
* Hugging Face Models
* ChromaDB
* Embeddings
* Retrieval-Augmented Generation (RAG)

## Other Tools

* Python Dotenv
* UUID
* Jinja2 Templates

---

# 📂 Project Structure

```text
SmartBot-AI-Chatbot/
│
├── app.py
├── chat.py
├── llm.py
├── rag.py
├── vector_store.py
├── models.py
├── extensions.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── index.html
│   ├── login.html
│   └── register.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── uploads/
│
└── .env
```

---

# 🚀 Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/SmartBot-AI-Chatbot.git

cd SmartBot-AI-Chatbot
```

## Create Virtual Environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your_secret_key

GROQ_API_KEY=your_groq_api_key
```

---

# ▶️ Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

# 🎯 Key Highlights

* Built a ChatGPT-style conversational AI application using Flask and Groq LLMs.
* Implemented Retrieval-Augmented Generation (RAG) with ChromaDB for document-based question answering.
* Added secure authentication, conversation management, and persistent chat history.
* Developed semantic search and source citation functionality for uploaded documents.

---

# 🔮 Future Improvements

* Long-Term Memory
* AI Agents Integration
* Streaming Responses
* User Profiles
* Conversation Sharing
* Advanced Knowledge Base Management

---

# 👨‍💻 Author

**Panchal Kavya**

B.Tech Computer Science & Engineering

Interested in:

* Artificial Intelligence
* Machine Learning
* Generative AI
* Backend Development
* Data Engineering

---

# ⭐ Support

If you found this project useful, consider giving it a **Star ⭐ on GitHub**.
