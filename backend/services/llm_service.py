
import ollama


MODEL_NAME = "qwen2.5:1.5b"


def generate_answer(question, context_chunks):

    if not context_chunks:
        return {
            "answer": "I couldn't find relevant information in your uploaded document.",
            "sources": []
        }

    context = ""

    sources = []

    for chunk in context_chunks:
        page_number = chunk["metadata"]["page_number"]

        context += f"\nPage {page_number}:\n{chunk['text']}\n"

        sources.append({
            "page_number": page_number,
            "filename": chunk["metadata"]["filename"]
        })

    prompt = f"""
You are DocuMind AI, an intelligent document assistant.

Answer the user's question using ONLY the information provided
in the document context below.

If the answer is not available in the context, clearly say
that the information is not available in the uploaded document.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

Provide a clear, accurate and easy-to-understand answer.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response["message"]["content"]

    unique_sources = []

    for source in sources:
        if source not in unique_sources:
            unique_sources.append(source)

    return {
        "answer": answer,
        "sources": unique_sources
    }
