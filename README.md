# IT Helpdesk Chatbot with Ticket Escalation

Answers common IT questions from a FAQ file and creates a support ticket when it cannot.

- Semantic search with sentence-transformers embeddings and cosine similarity
- Optional Gemini answer grounded in the matched FAQ entries (RAG)
- SQLite tickets
- Password-protected admin dashboard for status updates and replies

## Run

```bash
python -m venv venv
venv\Scripts\activate      # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env       # set ADMIN_PASSWORD, and optionally GOOGLE_API_KEY
streamlit run app.py
```
