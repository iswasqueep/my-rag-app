# Design and Evaluation

## Corporate Banking Cybersecurity Policy RAG Assistant

---

# 1. Project Overview

This project implements a Retrieval-Augmented Generation (RAG) application that answers questions about a Nigerian Banking Cybersecurity Policy Handbook.

Instead of relying solely on a Large Language Model (LLM), the application retrieves relevant policy content from an indexed document collection before generating an answer. This approach improves factual accuracy, reduces hallucinations, and ensures that responses remain grounded in the organization's policy documents.

The system combines semantic search, vector embeddings, and an LLM to provide accurate, explainable, and source-backed answers.

---

# 2. System Architecture

```
                    User
                      │
                      ▼
             Flask Web Application
                      │
                      ▼
              Query Processing Layer
                      │
      ┌───────────────┴────────────────┐
      ▼                                ▼
Chapter Retrieval              Semantic Retrieval
                                       │
                                       ▼
                             FAISS Vector Database
                                       │
                                       ▼
                           Retrieved Policy Chunks
                                       │
                                       ▼
                               Prompt Construction
                                       │
                                       ▼
                        Groq Llama 3.1 Large Language Model
                                       │
                                       ▼
                  Answer + Citations + Supporting Snippets
```

---

# 3. System Components

## 3.1 Document Ingestion

The ingestion pipeline is responsible for preparing policy documents for semantic retrieval.

The process includes:

- Reading PDF documents
- Extracting page-by-page text
- Cleaning formatting artifacts
- Chunking large documents
- Generating embeddings
- Creating metadata
- Building the FAISS vector index

The resulting vector database enables efficient semantic search over the handbook.

---

## 3.2 Chunking Strategy

The handbook is divided into overlapping chunks using a Recursive Character Text Splitter.

Configuration:

| Parameter | Value |
|-----------|------:|
| Chunk Size | 700–1000 characters |
| Chunk Overlap | 150–200 characters |

Chunk overlap preserves context between neighbouring chunks while improving retrieval quality.

---

## 3.3 Embedding Model

Embedding Model:

```
all-MiniLM-L6-v2
```

Reasons for selection:

- Fast inference
- Small memory footprint
- Strong semantic similarity performance
- Excellent compatibility with FAISS
- Open-source

The model converts each document chunk into a dense vector representation suitable for semantic search.

---

## 3.4 Vector Database

The application uses FAISS as its vector store.

Reasons for selecting FAISS include:

- High-speed similarity search
- Lightweight deployment
- Open source
- Easy integration with Sentence Transformers
- Scales well to thousands of document chunks

Cosine similarity is implemented by:

- Normalizing embeddings
- Using IndexFlatIP (Inner Product)

This generally provides better semantic matching than raw Euclidean distance.

---

## 3.5 Retrieval Strategy

The application combines several retrieval techniques.

### Chapter Retrieval

If the user asks for a specific chapter (e.g., "Summarize Chapter 3"), the system retrieves chunks directly from that chapter.

---

### Keyword Retrieval

Policy names and common cybersecurity terms are matched before semantic retrieval.

Examples include:

- Password Policy
- MFA
- PAM
- BYOD
- Incident Response
- VPN
- Third-Party Risk

---

### Semantic Retrieval

If no chapter or keyword match exists, semantic search retrieves the most relevant chunks using cosine similarity.

Top-k retrieval:

```
k = 5
```

The system initially retrieves more candidates before filtering duplicates.

---

### Result Diversification

To improve retrieval quality, duplicate and near-duplicate chunks are removed.

The system filters based on:

- Page number
- Similarity score
- Snippet overlap
- Duplicate content

This increases source diversity while reducing repetitive citations.

---

# 4. Prompt Engineering

Retrieved chunks are formatted into structured context before being sent to the LLM.

The prompt instructs the model to:

- Use only retrieved policy content
- Avoid hallucinations
- Refuse unsupported questions
- Provide professional responses
- Include citations

This ensures grounded responses.

---

# 5. Large Language Model

The application uses:

```
Groq API
```

with

```
Llama 3.1 8B Instant
```

Reasons:

- Fast inference
- Low latency
- High-quality reasoning
- Cost-effective
- Simple API integration

The LLM is responsible only for answer generation.

Document retrieval remains deterministic.

---

# 6. Guardrails

Several safeguards reduce hallucinations.

These include:

- Out-of-scope detection
- Similarity threshold
- Retrieval-first generation
- Citation requirement
- Prompt constraints

If no relevant policy content is found, the assistant responds that the requested information is unavailable rather than generating unsupported answers.

---

# 7. Evaluation Methodology

The system was evaluated across four dimensions.

## 7.1 Retrieval Quality

Evaluation Criteria

- Correct chapter retrieval
- Relevant policy retrieval
- Reduced duplicate citations
- Source diversity

Observed Result

The retriever consistently identified relevant policy sections while maintaining diverse supporting sources.

---

## 7.2 Groundedness

Definition

Measures whether generated answers are supported by retrieved evidence.

Method

Each answer was manually verified against the cited policy snippets.

Result

Generated responses remained grounded in retrieved policy content with no intentional hallucinations.

---

## 7.3 Citation Accuracy

The application returns:

- Source title
- Page number
- Supporting snippet

Users can verify every generated response against the original handbook.

---

## 7.4 Latency

Latency is measured for every request.

Typical performance:

| Stage | Approximate Time |
|--------|-----------------:|
| Retrieval | 50–150 ms |
| LLM Generation | 1–4 seconds |
| Total Response | 2–5 seconds |

Actual latency varies depending on Groq API response time.

---

# 8. Example Evaluation Questions

| Question | Expected Behaviour |
|-----------|-------------------|
| Summarize Chapter 3 | Retrieve Chapter 3 chunks |
| What does the Password Policy require? | Retrieve Password Policy |
| Explain MFA requirements | Retrieve Access Control policy |
| Describe PAM controls | Retrieve PAM policy |
| What is the BYOD policy? | Retrieve BYOD policy |
| Explain Incident Response | Retrieve Incident Response policy |

---

# 9. Design Decisions

## Why RAG?

Traditional LLMs may hallucinate policy content.

Retrieval-Augmented Generation grounds responses in the organization's handbook.

---

## Why FAISS?

FAISS offers:

- Fast search
- Efficient memory usage
- Excellent semantic search performance
- Simple deployment

---

## Why Sentence Transformers?

The chosen embedding model balances:

- Speed
- Memory
- Semantic quality

while remaining lightweight.

---

## Why Groq?

Groq provides:

- Very low latency
- High throughput
- Excellent Llama model support
- Free developer tier suitable for this project

---

# 10. Limitations

Current limitations include:

- Single-document corpus
- No hybrid BM25 retrieval
- No conversation memory
- No reranking model
- No authentication
- No document upload interface

---

# 11. Future Improvements

Potential enhancements include:

- Hybrid Search (BM25 + Vector Search)
- Cross-Encoder Reranking
- Streaming responses
- Multi-document collections
- User authentication
- Conversation memory
- Docker deployment
- Cloud hosting
- Role-based access control
- Automatic document ingestion

---

# 12. Conclusion

The project demonstrates a complete Retrieval-Augmented Generation pipeline for enterprise cybersecurity documentation.

The solution combines semantic retrieval, cosine similarity search, prompt engineering, and large language models to deliver accurate, explainable, and source-backed responses.

The modular architecture also provides a strong foundation for future enhancements such as hybrid retrieval, reranking, and cloud deployment.