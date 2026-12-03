# KnowLens — document knowledge search
A small personal project demonstrating the retrieval component of RAG. It does not generate LLM answers or perform semantic embedding search. SQLite FTS5 ranks keyword matches and returns exact source excerpts.
## Run
Python 3.11+ recommended. Create a virtual environment, install with pip install -r requirements.txt, then run python app.py. Open http://127.0.0.1:5000.
Or run docker compose up --build.
Use the editor to add plain-text articles, then search them. Everything stays in a local SQLite database. Use only non-sensitive documents. The app has no authentication and is intended for local demos.
## Tests
python -m unittest discover -v
## API
GET /api/documents; POST /api/documents (title, body); PUT or DELETE /api/documents/{id}; GET /api/search?q=query.
Architecture: browser → Flask → SQLite docs and FTS index. Transactional insert/update/delete keeps the index consistent. Parameterized SQL and tokenized queries prevent query injection. Future work: authentication, vector retrieval, chunking, LLM citations, evaluation.
## Publish to GitHub
Extract this ZIP into a folder, create an empty repository named know-lens, then commit the extracted files and push to your repository. GitHub Actions runs the tests automatically. Keep private data and local database files out of Git.

