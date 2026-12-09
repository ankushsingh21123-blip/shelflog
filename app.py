"""ShelfLog: full-stack stock tracker (Flask API + SQLite + single-page frontend).

Track items with a reorder level, post stock in/out movements, flag low stock
and show movement history. Synthetic demo only, no accounts. AI-assisted project.
"""
import os
import sqlite3
from flask import Flask, g, jsonify, request, Response
from page import PAGE


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("SHELFLOG_DB", "/tmp/shelflog.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, sku TEXT NOT NULL UNIQUE, name TEXT NOT NULL, qty INTEGER NOT NULL DEFAULT 0, reorder_level INTEGER NOT NULL DEFAULT 0);"
                "CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY, sku TEXT NOT NULL, delta INTEGER NOT NULL, note TEXT);")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def view(row):
        return {"sku": row["sku"], "name": row["name"], "qty": row["qty"],
                "reorder_level": row["reorder_level"], "low_stock": row["qty"] <= row["reorder_level"]}

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "shelflog"})

    @app.get("/api/items")
    def list_items():
        rows = db().execute("SELECT * FROM items ORDER BY sku").fetchall()
        return jsonify({"items": [view(r) for r in rows],
                        "low_stock": [r["sku"] for r in rows if r["qty"] <= r["reorder_level"]]})

    @app.post("/api/items")
    def add_item():
        d = request.get_json(silent=True) or {}
        sku = str(d.get("sku", "")).strip().upper()
        name = str(d.get("name", "")).strip()
        level = d.get("reorder_level", 0)
        if not sku or len(sku) > 20 or not name or len(name) > 60:
            return err("sku (max 20) and name (max 60) are required")
        if not isinstance(level, int) or level < 0:
            return err("reorder_level must be a whole number >= 0")
        try:
            db().execute("INSERT INTO items(sku,name,reorder_level) VALUES (?,?,?)", (sku, name, level))
            db().commit()
        except sqlite3.IntegrityError:
            return err("sku already exists", 409)
        return jsonify(view(db().execute("SELECT * FROM items WHERE sku=?", (sku,)).fetchone())), 201

    @app.post("/api/items/<sku>/movements")
    def move(sku):
        row = db().execute("SELECT * FROM items WHERE sku=?", (sku.upper(),)).fetchone()
        if not row:
            return err("not found", 404)
        d = request.get_json(silent=True) or {}
        delta = d.get("delta")
        if not isinstance(delta, int) or delta == 0:
            return err("delta must be a non-zero whole number")
        if row["qty"] + delta < 0:
            return err("movement would take stock below zero")
        db().execute("UPDATE items SET qty=qty+? WHERE sku=?", (delta, row["sku"]))
        db().execute("INSERT INTO movements(sku,delta,note) VALUES (?,?,?)", (row["sku"], delta, str(d.get("note", ""))[:80]))
        db().commit()
        fresh = db().execute("SELECT * FROM items WHERE sku=?", (row["sku"],)).fetchone()
        return jsonify(view(fresh)), 201

    @app.get("/api/items/<sku>/movements")
    def history(sku):
        if not db().execute("SELECT 1 FROM items WHERE sku=?", (sku.upper(),)).fetchone():
            return err("not found", 404)
        rows = db().execute("SELECT delta,note FROM movements WHERE sku=? ORDER BY id DESC LIMIT 10", (sku.upper(),)).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.delete("/api/items/<sku>")
    def delete_item(sku):
        db().execute("DELETE FROM movements WHERE sku=?", (sku.upper(),))
        cur = db().execute("DELETE FROM items WHERE sku=?", (sku.upper(),))
        db().commit()
        return (jsonify({"deleted": sku.upper()}) if cur.rowcount else err("not found", 404))

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
