from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
import sqlite3

app = FastAPI()

def get_db():
    conn = sqlite3.connect("todos.db")
    conn.execute("""
                 CREATE TABLE IF NOT EXISTS todos(
                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                     title TEXT NOT NULL
                 )
            """)
    conn.commit() #変更を保存
    return conn

@app.get("/", response_class=HTMLResponse)
def index():
    conn = get_db() #DBに接続
    todos = conn.execute("SELECT id, title FROM todos").fetchall()
    conn.close() #接続を閉じる
    items = "".join(
        f'<li>{t[1]} <form action="/delete/{t[0]}" method="post" style="display:inline">'
        f'<button type="submit">削除</button></form></li>'
        for t in todos)
    return f"""
    <html>
        <body>
            <h1>ToDoリスト</h1>
            <ul>{items}</ul>
            <form action="/add" method="post">
                <input name="title" placeholder="タスクを入力">
                <button type="submit">追加</button>
            </form>
        </body>
    </html>
    """

@app.post("/add")
def add(title: str = Form("")):
    if title:
        conn = get_db()
        conn.execute("INSERT INTO todos (title) VALUES (?)", (title,))
        conn.commit()
        conn.close()
    return RedirectResponse("/", status_code=303)

@app.post("/delete/{todo_id}")
def delete(todo_id: int):
    conn = get_db()
    conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return RedirectResponse("/", status_code=303)