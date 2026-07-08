# 🛡️ Corporate Banking Cybersecurity Policy RAG Assistant

A Retrieval-Augmented Generation (RAG) web application that answers questions about a Nigerian Banking Cybersecurity Policy Handbook using semantic search and Large Language Models (LLMs).

This project was developed as part of the **Quantic School of Business and Technology – AI Engineering Project**.

---

# Features

- Retrieval-Augmented Generation (RAG)
- Semantic search using Sentence Transformers
- FAISS vector database
- Groq LLM integration (Llama 3.1)
- PDF ingestion and indexing
- Metadata-aware retrieval
- Chapter-aware search
- Cosine similarity search
- Guardrails for out-of-scope questions
- Source citations with:
  - Document title
  - Page number
  - Supporting snippet
- Web chat interface built with Flask
- Health endpoint
- Modular architecture

---

# Project Structure

```
my-rag-app/
│
├── corpus/
│   └── Nigerian_Bank_Cybersecurity_Handbook.pdf
│
├── faiss_db/
│   ├── index.faiss
│   ├── metadata.pkl
│   └── config.json
│
├── templates/
│   └── index.html
│
├── app.py
├── ingest.py
├── retriever.py
├── llm.py
├── prompts.py
├── config.py
├── requirements.txt
├── .env
└── README.md
```

---

# System Architecture

```
                 User
                  │
                  ▼
            Flask Web App
                  │
                  ▼
           Retrieval Layer
                  │
      ┌───────────┴────────────┐
      ▼                        ▼
Chapter Search          Semantic Search
                               │
                               ▼
                       FAISS Vector Store
                               │
                               ▼
                   Retrieved Policy Chunks
                               │
                               ▼
                        Prompt Builder
                               │
                               ▼
                      Groq Llama 3.1 LLM
                               │
                               ▼
          Generated Answer + Citations
```

---

# Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Backend |
| Flask | Web framework |
| FAISS | Vector database |
| Sentence Transformers | Text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| Groq API | LLM inference |
| Llama 3.1 8B Instant | Language model |
| HTML/CSS/JavaScript | Frontend |

---

# Installation

Clone the repository.

```bash
git clone https://github.com/YOUR_USERNAME/my-rag-app.git

cd my-rag-app
```

Create a virtual environment.

Windows

```bash
python -m venv .venv

.venv\Scripts\activate
```

Linux / macOS

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file.

```
GROQ_API_KEY=YOUR_GROQ_API_KEY
```

Obtain a free API key from:

https://console.groq.com/

---

# Preparing the Vector Database

Place your handbook inside:

```
corpus/
```

Run:

```bash
python ingest.py
```

This will:

- Parse PDF documents
- Clean text
- Chunk documents
- Generate embeddings
- Build the FAISS index
- Store metadata

---

# Running the Application

```bash
python app.py
```

Open:

```
http://localhost:5000
```

---

# API Endpoints

## Home

```
GET /
```

Returns the web chat interface.

---

## Chat

```
POST /chat
```

Request

```json
{
    "question":"What does the Password Policy require?"
}
```

Response

```json
{
    "answer":"...",
    "citations":[...],
    "latency_ms":245.32
}
```

---

## Health

```
GET /health
```

Returns application status.

---

# Retrieval Pipeline

The application retrieves information using multiple retrieval strategies:

1. Chapter search
2. Keyword search
3. Semantic search
4. Deduplication
5. Citation ranking

Top-k retrieval uses **k=5**.

Cosine similarity is used with normalized embeddings.

---

# Guardrails

The assistant:

- Answers only using retrieved policy content.
- Refuses questions outside the document corpus.
- Uses citations for every response.
- Does not hallucinate unsupported information.

---

# Example Questions

- Summarize Chapter 3.
- What does the Password Policy require?
- What are the MFA requirements?
- Explain the Incident Response Policy.
- What is the purpose of the Acceptable Use Policy?
- What controls exist for Privileged Access Management?
- What are the Third-Party Risk requirements?
- What is the BYOD Policy?

---

# Evaluation

The system is evaluated using:

- Groundedness
- Citation Accuracy
- Retrieval Quality
- Latency
- Answer Quality

Evaluation details are available in:

```
design-and-evaluation.md
```

---

# AI Tools Used

Development was accelerated using AI-assisted software engineering tools including ChatGPT for:

- architecture design
- retrieval improvements
- prompt engineering
- code refactoring
- documentation
- debugging

Further details are available in:

```
ai-tooling.md
```

---

# Future Improvements

- Hybrid BM25 + Vector Search
- Cross-Encoder Re-ranking
- Multi-document retrieval
- Conversation memory
- Streaming responses
- User authentication
- Docker support
- Cloud deployment
- Role-based access

---

# License

This project is for educational purposes as part of the Quantic AI Engineering Project.