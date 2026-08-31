# 🐾 Tabby — AI Code Assistant

> **An intelligent, repository-aware AI coding assistant that understands your codebase before answering your questions.**

Tabby is an AI-powered code assistant designed to help developers **understand, explore, and debug entire software repositories using natural language**.

Instead of asking an AI about isolated pieces of code, Tabby allows you to provide a GitHub repository and ask questions such as:

* *"How does authentication work in this project?"*
* *"Where is the API endpoint for user registration?"*
* *"Explain the structure of this repository."*
* *"Which file handles database operations?"*
* *"Why might this function be causing an error?"*
* *"What does this component do?"*

Tabby analyzes the repository, creates a searchable representation of its code, retrieves the most relevant files for each question, and uses a local Large Language Model (LLM) to generate a context-aware answer.

---

## ✨ Why Tabby?

Large language models are powerful, but they don't automatically understand the structure of your entire project.

If you simply paste a question into an AI chatbot, it may:

* Miss important files
* Lack knowledge of your project architecture
* Give generic answers
* Hallucinate code that doesn't exist
* Struggle with large repositories

Tabby solves this by creating a **codebase-aware Retrieval-Augmented Generation (RAG) pipeline**.

### Traditional AI

```text
Developer Question
        ↓
       LLM
        ↓
Generic Answer
```

### Tabby

```text
             GitHub Repository
                    ↓
              Clone Repository
                    ↓
                Parse Code
                    ↓
              Chunk Documents
                    ↓
             Generate Embeddings
                    ↓
              Store in ChromaDB
                    ↓
             Developer Question
                    ↓
             Semantic Retrieval
                    ↓
             Hybrid Ranking
                    ↓
          Relevant Code Context
                    ↓
          Local Qwen LLM via Ollama
                    ↓
             Context-Aware Answer
```

---

# 🚀 Key Features

## 📂 1. GitHub Repository Indexing

Tabby accepts a repository URL and automatically prepares the project for AI-powered analysis.

The backend:

1. Clones the repository
2. Reads the project files
3. Parses the source code
4. Builds code documents
5. Generates vector embeddings
6. Stores the embeddings
7. Creates a repository summary

The indexing API also exposes progress information so the interface can show the current indexing stage.

---

## 🧠 2. Repository-Aware AI

Tabby does not treat every question as a generic AI question.

It first searches the indexed repository to find code that is relevant to the user's query.

For example:

```text
Question:
"Where is authentication implemented?"
```

Tabby searches the repository and identifies relevant files such as:

```text
backend/auth.py
backend/routes/login.py
services/user_service.py
```

Those files are then supplied to the LLM as context.

---

## 🔎 3. Semantic Code Search

The project uses **Sentence Transformers** to convert code documents and user questions into vector embeddings.

The current embedding model is:

```text
all-MiniLM-L6-v2
```

This allows Tabby to search for code based on **meaning**, rather than only exact keyword matches.

For example, a user could ask:

```text
"Where do we verify a user's password?"
```

even if the code uses terms such as:

```python
check_credentials()
verify_hash()
authenticate_user()
```

---

## 🗄️ 4. Vector Database

Tabby uses **ChromaDB** as its vector database.

The indexed code is stored together with metadata such as the source file path.

This allows the system to efficiently retrieve the most relevant code snippets for a question.

```text
Code
 ↓
Embedding
 ↓
ChromaDB
 ↓
Similarity Search
 ↓
Relevant Code
```

---

## 🎯 5. Hybrid Retrieval

Tabby combines semantic retrieval with keyword-based ranking.

The retrieval pipeline considers:

* Semantic similarity
* Keyword relevance
* File type
* Important project files
* Query category

This helps improve the quality of the context provided to the LLM.

---

## 🧩 6. Query Classification

Tabby automatically classifies questions into different categories, including:

| Query Type | Example                                  |
| ---------- | ---------------------------------------- |
| UI         | "Where is the background color defined?" |
| Backend    | "Which API handles login?"               |
| Summary    | "What is this project about?"            |
| Debug      | "Why is this function failing?"          |
| General    | General repository questions             |

The classification can also influence which files are considered during retrieval.

For example, UI questions can prioritize files such as:

```text
.css
.scss
.html
.tsx
.jsx
```

while backend questions can prioritize:

```text
.py
.js
.ts
```

---

## 📚 7. Context Building

After retrieving relevant code, Tabby builds a structured context containing:

* File names
* Relevant code
* Repository information

The context is then passed to the AI model.

This allows the model to answer based on the **actual source code of the repository** rather than guessing.

---

## 🤖 8. Local AI with Ollama

Tabby uses **Ollama** to run the language model locally.

The current implementation uses:

```text
Qwen2.5 3B
```

This makes the system suitable for local/private development environments where source code should not necessarily be sent to an external AI service.

The model receives the retrieved repository context and generates the final response.

---

# 🏗️ Architecture

```text
                         ┌─────────────────────┐
                         │      Tabby UI       │
                         │   Web Interface     │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │     FastAPI         │
                         │      Backend        │
                         └──────────┬──────────┘
                                    │
                ┌───────────────────┼───────────────────┐
                │                   │                   │
                ▼                   ▼                   ▼
        Repository Manager     Code Parser        Repo Analyzer
                │                   │                   │
                ▼                   ▼                   ▼
          GitHub Repository     Code Documents      Project Summary
                                    │
                                    ▼
                               Code Chunker
                                    │
                                    ▼
                              Code Embedder
                                    │
                                    ▼
                              ChromaDB
                           Vector Database
                                    │
                                    ▼
                              RAG Engine
                                    │
                     ┌──────────────┴──────────────┐
                     │                             │
                     ▼                             ▼
              Semantic Search               Keyword Ranking
                     │                             │
                     └──────────────┬──────────────┘
                                    ▼
                            Relevant Context
                                    │
                                    ▼
                              Ollama + Qwen
                                    │
                                    ▼
                              AI Response
```

---

# 🧱 Project Structure

```text
Tabby-Ai-Code-Assistant/
│
├── backend/
│   │
│   ├── api/
│   │   └── server.py
│   │
│   ├── core/
│   │   ├── chunker.py
│   │   ├── code_parser.py
│   │   ├── context_builder.py
│   │   ├── embedder.py
│   │   ├── rag_engine.py
│   │   ├── repo_analyzer.py
│   │   ├── repo_manager.py
│   │   ├── retriever.py
│   │   └── vector_db.py
│   │
│   ├── repos/
│   │
│   └── services/
│       ├── indexing_service.py
│       └── query_service.py
│
├── repos/
│   ├── Portfolio/
│   ├── TABBYY/
│   ├── developer-portfolios/
│   └── ...
│
└── tabby-ui/
```

The backend is organized around separate components for repository management, parsing, chunking, embeddings, vector storage, retrieval, RAG, and API handling.

---

# ⚙️ How Tabby Works

## Step 1 — Provide a Repository

The user provides a GitHub repository URL.

```text
https://github.com/username/project
```

---

## Step 2 — Repository Cloning

Tabby clones the repository into its local repository directory.

```text
GitHub
  ↓
Repository Manager
  ↓
Local Repository
```

---

## Step 3 — Code Parsing

The parser reads the repository and converts source files into structured documents.

Each document contains information such as:

```text
File Path
Language
Code Content
```

---

## Step 4 — Code Chunking

Large source files are divided into smaller chunks.

This makes it easier to search through large repositories and provide manageable context to the AI.

The current chunker uses configurable chunk size and overlap values.

---

## Step 5 — Embedding Generation

Each code document is converted into a vector representation using Sentence Transformers.

```text
Source Code
     ↓
Sentence Transformer
     ↓
Vector Embedding
```

The embeddings are normalized before being stored.

---

## Step 6 — Store in ChromaDB

The embeddings and file metadata are stored in ChromaDB.

```text
Code Chunk
    +
Embedding
    +
File Path
       ↓
    ChromaDB
```

---

## Step 7 — User Asks a Question

Example:

```text
"How does the login system work?"
```

---

## Step 8 — Retrieve Relevant Code

The question is converted into an embedding and compared against the indexed repository.

Tabby retrieves candidate code sections and applies additional ranking.

---

## Step 9 — Build Context

The best matching code sections are combined into a context for the language model.

---

## Step 10 — Generate Answer

The context is sent to:

```text
Ollama
   ↓
Qwen2.5:3b
   ↓
AI-generated explanation
```

The model is instructed to analyze the repository and use the supplied source code as its primary source.

---

# 🔌 Backend API

The FastAPI backend currently exposes endpoints for the core workflow.

### Health Check

```http
GET /
```

Returns:

```json
{
  "message": "Tabby backend running"
}
```

### Index Repository

```http
POST /index_repo
```

Example request:

```json
{
  "repo_url": "https://github.com/username/project.git"
}
```

This triggers repository cloning, parsing, embedding generation, vector storage, and repository analysis.

### Indexing Status

```http
GET /index_status
```

Returns the current indexing state and progress.

Example:

```json
{
  "status": "running",
  "progress": 60,
  "step": "Embedding"
}
```

### List Files

```http
GET /files
```

Returns files available in the indexed repository.

### Read File

```http
GET /file?path=<file-path>
```

Returns the contents of a requested file.

### Ask Tabby

```http
POST /ask
```

Example:

```json
{
  "question": "Where is authentication implemented?"
}
```

The question is processed through the RAG pipeline and the AI response is returned.

These endpoints are implemented in the FastAPI server.

---

# 🛠️ Technology Stack

| Technology                     | Purpose                             |
| ------------------------------ | ----------------------------------- |
| **Python**                     | Backend and AI pipeline             |
| **FastAPI**                    | REST API                            |
| **Sentence Transformers**      | Code embeddings                     |
| **ChromaDB**                   | Vector database                     |
| **Ollama**                     | Local LLM runtime                   |
| **Qwen2.5 3B**                 | AI language model                   |
| **RAG**                        | Repository-aware question answering |
| **Git**                        | Repository retrieval                |
| **HTML/CSS/JS/React-based UI** | Frontend interface                  |

---

# 🔐 Privacy-First Design

One of Tabby's important goals is to support **local code analysis**.

Instead of requiring source code to be uploaded to a third-party AI API, the current architecture uses:

```text
Developer Machine
      │
      ├── Repository
      ├── Embeddings
      ├── ChromaDB
      └── Ollama + Qwen
              │
              ▼
          AI Analysis
```

This makes the architecture suitable for projects where source-code privacy is important.

---

# 💡 Example Use Cases

### 👨‍💻 Understanding an unfamiliar project

> "Explain the architecture of this repository."

### 🔍 Finding code

> "Where is the user authentication implemented?"

### 🐛 Debugging

> "Why could this API return a 500 error?"

### 🧠 Learning a codebase

> "Explain how data flows from the frontend to the backend."

### 🎨 UI investigation

> "Where is the dashboard background color defined?"

### 🔌 API discovery

> "Which file contains the user registration endpoint?"

### 📁 Repository exploration

> "List the important files and explain their purpose."

---

# 🎯 Project Goal

The goal of Tabby is to make large and unfamiliar codebases easier to understand by combining:

**Repository Analysis + Semantic Search + RAG + Local LLMs**

Instead of developers manually searching through hundreds or thousands of files, Tabby acts as an intelligent layer over the repository.

```text
             Developer
                 │
                 ▼
          Natural Language
                 │
                 ▼
              Tabby
                 │
       ┌─────────┴─────────┐
       ▼                   ▼
  Code Retrieval       AI Reasoning
       │                   │
       └─────────┬─────────┘
                 ▼
          Useful Answer
```

---

# 🚧 Current Limitations

Tabby is currently an evolving project.

Some areas that can be improved include:

* More advanced AST-aware code chunking
* Better cross-file dependency understanding
* More accurate hybrid retrieval
* Incremental repository indexing
* Support for larger codebases
* Conversation memory
* Code modification capabilities
* Automated bug fixing
* Multi-language optimization
* Authentication and production security
* More sophisticated agent/tool integration

---

# 🔮 Future Roadmap

### Phase 1 — Code Understanding

* [x] Repository indexing
* [x] Code parsing
* [x] Code embeddings
* [x] Vector search
* [x] RAG-based question answering
* [x] Local LLM integration

### Phase 2 — Intelligent Development

* [ ] Multi-turn conversations
* [ ] Better code navigation
* [ ] Symbol-level retrieval
* [ ] Dependency graph visualization
* [ ] Improved debugging assistance

### Phase 3 — AI Coding Agent

* [ ] Generate code changes
* [ ] Modify files
* [ ] Create patches
* [ ] Run tests
* [ ] Analyze errors
* [ ] Suggest fixes

### Phase 4 — Collaborative Development

* [ ] User accounts
* [ ] Team workspaces
* [ ] Shared repositories
* [ ] Project history
* [ ] Permission management

---

# 🤝 Contributing

Contributions, ideas, bug reports, and improvements are welcome.

If you would like to contribute:

```bash
git clone https://github.com/parth123543/Tabby-Ai-Code-Assistant.git

cd Tabby-Ai-Code-Assistant

git checkout -b feature/your-feature
```

Make your changes, test them, and open a pull request.

---

# 📄 License

Add your preferred open-source license here.

For example:

```text
MIT License
```

---

# 👥 Team

**Tabby AI Code Assistant**

Built as an AI-powered developer tool focused on repository understanding, semantic code retrieval, and context-aware assistance.

---

## ⭐ Vision

> **"Don't just ask AI about your code. Let AI understand your entire codebase."**

Tabby aims to bridge the gap between **Large Language Models and real-world software repositories**, giving developers an intelligent assistant that can search, understand, explain, and eventually work directly with their codebase.
