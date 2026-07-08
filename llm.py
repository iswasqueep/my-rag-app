from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL
from prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

client = Groq(api_key=GROQ_API_KEY)


def build_context(retrieved_chunks: list):
    context_blocks = []

    for i, chunk in enumerate(retrieved_chunks, start=1):
        context_blocks.append(
            f"Source {i}\n"
            f"ID: {chunk.get('id', 'N/A')}\n"
            f"Title: {chunk.get('title', 'N/A')}\n"
            f"Page: {chunk.get('page', 'N/A')}\n"
            f"Snippet:\n{chunk.get('content') or chunk.get('snippet', '')}"
        )

    return "\n\n".join(context_blocks)


def generate_llm_answer(question: str, retrieved_chunks: list):
    if not retrieved_chunks:
        return {
            "answer": (
                "I can only answer questions about the available corporate banking "
                "cybersecurity policy documents. I could not find relevant policy "
                "content for your question."
            ),
            "full_content": "",
            "has_more": False,
            "citations": []
        }

    context = build_context(retrieved_chunks)

    prompt = USER_PROMPT_TEMPLATE.format(
        context=context,
        question=question
    )

    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=700
        )

        answer = response.choices[0].message.content.strip()

        return {
            "answer": answer,
            "full_content": answer,
            "has_more": False,
            "citations": retrieved_chunks
        }

    except Exception as e:
        fallback_answer = (
            "The policy content was retrieved successfully, but the LLM service "
            "could not generate a response.\n\n"
            f"Reason: {str(e)}\n\n"
            "Retrieved policy evidence:\n"
        )

        for i, chunk in enumerate(retrieved_chunks, start=1):
            fallback_answer += (
                f"\n{i}. {chunk.get('title', 'Untitled')} "
                f"(Page {chunk.get('page', 'N/A')})\n"
                f"{(chunk.get('content') or chunk.get('snippet', ''))[:500]}...\n"
            )

        return {
            "answer": fallback_answer,
            "full_content": fallback_answer,
            "has_more": False,
            "citations": retrieved_chunks
        }