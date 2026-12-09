# ShelfLog

Full-stack stock tracker: Flask API + SQLite + single-page frontend. Add items with a reorder level, post stock-in and stock-out movements, see low-stock flags and a movement history per item.

AI-assisted practice project with synthetic data only. Built for a full-stack internship application.

API: `GET /api/health`, `GET/POST /api/items`, `POST/GET /api/items/<sku>/movements`, `DELETE /api/items/<sku>`.

Run tests: `pip install flask pytest && pytest -q` (7 tests).
