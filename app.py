import os
import random
import sqlite3
import string
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "market.db")


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            game TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            seller TEXT NOT NULL,
            rating REAL NOT NULL,
            badge TEXT
        )
    """)
    c.execute("SELECT COUNT(*) FROM items")
    if c.fetchone()[0] == 0:
        demo_items = [
            ("1000 V-Bucks + Боевой пропуск (Подарок)", "Fortnite", "Валюта", 590, "ProSeller_RU", 4.9, "Мгновенно"),
            ("Нож Керамбит | Автотроника (После полевых)", "CS2", "Скины", 14500, "SkinMaster", 5.0, "Топ продаж"),
            ("Аккаунт 60 AR | 5 Легендарок + Почта", "Genshin Impact", "Аккаунты", 2300, "TeyvatShop", 4.8, "Гарантия"),
            ("Подписка Telegram Premium на 3 месяца", "Telegram", "Подписки", 850, "DigitalFox", 4.9, "Без входа"),
            ("Пополнение Steam (Любой регион, 0% комиссия)", "Steam", "Пополнение", 500, "FastPay", 5.0, "Автовыдача"),
            ("Ключ активации Cyberpunk 2077: Phantom Liberty", "Steam", "Ключи", 1890, "GameKeyStore", 4.7, "Лицензия"),
        ]
        c.executemany("""
            INSERT INTO items (title, game, category, price, seller, rating, badge)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, demo_items)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db_connection()
    items = conn.execute("SELECT * FROM items ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", items=items)


@app.route("/api/buy/<int:item_id>", methods=["POST"])
def buy_item(item_id):
    conn = get_db_connection()
    item = conn.execute("SELECT id, title FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    if not item:
        return jsonify({"status": "error", "message": "Товар не найден"}), 404

    fake_key = "-".join(
        "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
        for _ in range(4)
    )
    return jsonify({
        "status": "success",
        "message": "Демо-оплата прошла успешно!",
        "delivery_data": f"DEMO-KEY-{fake_key} (Товар: {item['title']} | Активация в демо-лаунчере)"
    })


@app.route("/api/add", methods=["POST"])
def add_item():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip() or "Тестовый лот"
    game = str(data.get("game", "")).strip() or "CS2"
    category = str(data.get("category", "")).strip() or "Разное"

    try:
        price = int(data.get("price", 100))
    except (TypeError, ValueError):
        price = 100

    if price <= 0:
        price = 100

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO items (title, game, category, price, seller, rating, badge)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        title[:120],
        game[:40],
        category[:40],
        min(price, 10_000_000),
        "DemoUser",
        5.0,
        "Новинка"
    ))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)