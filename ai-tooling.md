# AI Tooling Report

## Corporate Banking Cybersecurity Policy RAG Assistant

---

# Overview

Artificial Intelligence tools were used throughout the development of this project to accelerate software engineering tasks, improve code quality, assist with debugging, and enhance documentation.

All AI-generated suggestions were reviewed, tested, and adapted before being incorporated into the final application.

---

# AI Tools Used

| Tool | Purpose |
|------|---------|
| ChatGPT (OpenAI) | Architecture design, code refactoring, debugging, prompt engineering, documentation, UI improvements |
| Groq API | Large Language Model inference using Llama 3.1 for answer generation |
| GitHub | Version control and project management |

---

# How AI Was Used

## 1. Application Architecture

AI assisted in restructuring the project from a single-file application into a modular architecture.

The application was separated into:

- app.py
- ingest.py
- retriever.py
- llm.py
- prompts.py
- config.py

This separation improved maintainability and readability.

---

## 2. Retrieval Improvements

AI provided recommendations for improving retrieval quality, including:

- Increasing Top-k retrieval from 2 to 5
- Switching from Euclidean distance to cosine similarity
- Normalizing embeddings
- Removing duplicate retrieval results
- Improving source diversity
- Chapter-aware retrieval
- Keyword-based retrieval

These changes improved answer quality and citation relevance.

---

## 3. Prompt Engineering

AI assisted with designing prompts for the language model.

Prompt improvements included:

- Restricting answers to retrieved policy content
- Preventing hallucinations
- Requiring source citations
- Producing concise and professional responses

---

## 4. Frontend Improvements

AI assisted in improving the user interface by:

- Displaying supporting snippets
- Showing page numbers
- Showing source titles
- Improving citation formatting
- Adding latency information
- Improving chat layout

---

## 5. Debugging

AI was used to troubleshoot several issues, including:

- FAISS retrieval configuration
- Groq API integration
- Environment variable loading
- Duplicate citations
- Similarity threshold tuning
- HTML rendering issues
- Flask routing
- Python dependency errors

---

## 6. Documentation

AI assisted with drafting:

- README.md
- Design and Evaluation
- This AI Tooling Report

All documentation was reviewed and tailored to accurately reflect the implemented system.

---

# Human Oversight

Although AI accelerated development, every significant change was manually reviewed and verified.

Verification activities included:

- Running the application locally
- Testing API endpoints
- Inspecting retrieval results
- Validating generated answers against the handbook
- Confirming citation accuracy
- Fixing implementation issues where AI suggestions required adjustment

No AI-generated code was accepted without testing.

---

# Limitations of AI Assistance

AI-generated suggestions occasionally required refinement.

Examples include:

- Retrieval logic that produced duplicate citations
- Prompt adjustments to improve grounded responses
- User interface formatting improvements
- Configuration corrections for environment variables

These issues were resolved through manual testing and iterative development.

---

# Responsible Use of AI

AI was used as a software engineering assistant rather than an autonomous developer.

Final decisions regarding:

- system architecture
- retrieval strategy
- prompt design
- code implementation
- testing
- documentation

were made by the project developer.

---

# Conclusion

AI tools significantly improved development efficiency by assisting with software design, debugging, prompt engineering, and documentation.

The final system represents a combination of AI-assisted development and manual engineering, with all generated outputs reviewed, validated, and integrated into the completed Retrieval-Augmented Generation application.