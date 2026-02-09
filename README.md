# VIT Assistant — Neon RAG Chat

This project is a simple Retrieval-Augmented Generation (RAG) chat over PDFs. The backend (`api.py`) exposes a POST `/ask` endpoint which the frontend consumes.

Quick start

1. Create a Python virtual environment and install dependencies (recommended):

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

If you don't have a `requirements.txt`, install these packages:

```bash
pip install fastapi uvicorn sentence-transformers faiss-cpu pypdf numpy
```

2. Run the backend (default port 8000):

```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

3. Serve the frontend and open it in your browser:

- Option A (quick): open `frontend/index.html` directly in your browser. Note: Fetch requests may be blocked by CORS/policy when opened via `file://`.

- Option B (recommended): serve the `frontend` directory with a simple static server (runs on port 8001):

```bash
cd frontend
python -m http.server 8001
```

Then browse to `http://localhost:8001` while the backend is running at `http://localhost:8000`.

4. Usage

- Type a question in the input and press Enter (or Ctrl+Enter) to send.
- The frontend POSTs to `/ask` on the same origin. If you serve frontend on a different port, update `script.js` to point to the backend URL (for example `http://localhost:8000/ask`).

Optional: Serve frontend from the FastAPI backend

If you'd like the backend to serve the frontend static files so both are same-origin, add this to `api.py`:

```py
from fastapi.staticfiles import StaticFiles
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
```

This makes the frontend available at `http://localhost:8000` and avoids CORS issues.

Troubleshooting

- If embeddings or FAISS fail to build, ensure `sentence-transformers` and `faiss-cpu` are installed for your platform.
- If the browser shows CORS errors, either serve both frontend and backend from the same origin or configure CORS in FastAPI (using `fastapi.middleware.cors.CORSMiddleware`).
