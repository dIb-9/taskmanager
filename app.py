import os
import time
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# -------------------------------------------------------------------
# Config pulled from environment variables (set via ConfigMap/Secret)
# -------------------------------------------------------------------
DB_HOST     = os.environ.get("DB_HOST", "mysql-service")
DB_PORT     = int(os.environ.get("DB_PORT", 3306))
DB_NAME     = os.environ.get("DB_NAME", "taskdb")
DB_USER     = os.environ.get("DB_USER", "taskuser")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "changeme")   # injected via Secret
BG_COLOR    = os.environ.get("BG_COLOR", "#ffffff")        # injected via ConfigMap


def get_connection():
    """Create and return a new MySQL connection."""
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def init_db():
    """
    Create the tasks table if it doesn't exist yet.
    Retries up to 10 times with a 3-second delay to handle
    the case where MySQL isn't ready yet when the app starts.
    """
    for attempt in range(10):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id      INT AUTO_INCREMENT PRIMARY KEY,
                    title   VARCHAR(255) NOT NULL,
                    done    BOOLEAN DEFAULT FALSE
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
            print("Database initialised successfully.")
            return
        except Exception as e:
            print(f"DB not ready (attempt {attempt + 1}/10): {e}")
            time.sleep(3)
    raise RuntimeError("Could not connect to MySQL after 10 attempts.")


# -------------------------------------------------------------------
# Routes
# -------------------------------------------------------------------

@app.route("/")
def index():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    tasks  = cursor.fetchall()
    cursor.close()
    conn.close()
    # BG_COLOR is passed to the template so it can be applied inline
    return render_template("index.html", tasks=tasks, bg_color=BG_COLOR, db_host=DB_HOST)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    if title:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
        conn.commit()
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>")
def toggle_task(task_id):
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET done = NOT done WHERE id = %s", (task_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("index"))


# -------------------------------------------------------------------
# Entry point
# -------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
