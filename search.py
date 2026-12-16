"""Semantic search over the FAQ file, plus an optional LLM answer (RAG)."""
import os

import numpy as np

MIN_SCORE = 0.45  # cosine similarity below this means "no good match"; tune on your own questions


def load_faq(path="faq.md"):
    """Each '## heading' section of the file is one searchable chunk."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return [part.strip() for part in text.split("\n## ")[1:]]


def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed(model, texts):
    return model.encode(texts, normalize_embeddings=True)


def search(model, question, chunks, vectors, top_k=2):
    """Return [(score, chunk)] for good matches, best first."""
    scores = np.dot(vectors, embed(model, [question])[0])  # cosine, as vectors are normalized
    best = np.argsort(scores)[::-1][:top_k]
    return [(float(scores[i]), chunks[i]) for i in best if scores[i] >= MIN_SCORE]


def answer(question, matches):
    """Ask Gemini to answer from the matches. Without a key, show the best FAQ entry."""
    fallback = matches[0][1]
    key = os.getenv("GOOGLE_API_KEY")
    if not key:
        return fallback
    context = "\n\n".join(chunk for _, chunk in matches)
    prompt = (
        "You are an IT helpdesk assistant. Answer using only the context. "
        "If the context does not answer the question, reply exactly NO_ANSWER.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    try:
        from google import genai
        client = genai.Client(api_key=key)
        model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        reply = (client.models.generate_content(model=model, contents=prompt).text or "").strip()
    except Exception as error:
        print(f"LLM call failed: {error}")
        return fallback
    if not reply or "NO_ANSWER" in reply:
        return None
    return reply
