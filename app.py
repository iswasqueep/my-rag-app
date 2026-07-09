import time
import os
from app import app
from flask import Flask, request, jsonify, render_template

from config import LLM_MODEL, EMBEDDING_MODEL
from retriever import retrieve_chunks, get_retriever_status
from llm import generate_llm_answer

app = Flask(__name__, template_folder="templates")


@app.route("/")
def index_view():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    start_time = time.time()

    data = request.get_json() or {}
    user_question = data.get("question", "").strip()

    if not user_question:
        return jsonify({"error": "Missing question"}), 400

    chunks = retrieve_chunks(user_question, k=5)
    result = generate_llm_answer(user_question, chunks)

    latency_ms = (time.time() - start_time) * 1000

    return jsonify({
        "answer": result["answer"],
        "full_content": result["full_content"],
        "has_more": result["has_more"],
        "citations": result["citations"],
        "latency_ms": round(latency_ms, 2)
    })


@app.route("/health", methods=["GET"])
def health():
    status = get_retriever_status()

    return jsonify({
        "status": "healthy",
        "database_loaded": status["database_loaded"],
        "metadata_count": status["metadata_count"],
        "llm_model": LLM_MODEL,
        "embedding_model": EMBEDDING_MODEL
    })


@app.route("/clear", methods=["POST"])
def clear_buffer():
    print("[INFO] Chat buffer clear instruction received. Context reset.")
    return jsonify({"status": "buffer cleared successfully"}), 200


if __name__ == "__main__":
    # Fallback to 5000 locally, but use Render's dynamic port in production
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)