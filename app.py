import os
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from database import get_db, init_db

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")

@app.before_request
def setup_database():
    if not app.config.get("db_ready"):
        init_db()
        app.config["db_ready"] = True

def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    db = get_db()
    user = db.execute("SELECT id, name, email FROM users WHERE id = %s", (user_id,)).fetchone()
    db.close()
    return user

@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Enter your name, a valid email, and a password with at least 6 characters.", "error")
            return redirect(url_for("register"))
        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = %s", (email,)).fetchone()
        if existing:
            db.close()
            flash("An account with that email already exists.", "error")
            return redirect(url_for("register"))
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                       (name, email, generate_password_hash(password)))
        db.commit()
        user_id = cursor.lastrowid
        db.close()
        session["user_id"] = user_id
        flash("Your account has been created.", "success")
        return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT id, password_hash FROM users WHERE email = %s", (email,)).fetchone()
        db.close()
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Incorrect email or password.", "error")
            return redirect(url_for("login"))
        session["user_id"] = user["id"]
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    db = get_db()
    habits = db.execute("""
        SELECT h.*,
        (SELECT COUNT(*) FROM habit_logs l WHERE l.habit_id = h.id AND l.completed_on = %s) AS done_today
        FROM habits h WHERE h.user_id = %s ORDER BY h.created_at DESC
    """, (date.today().isoformat(), user["id"])).fetchall()
    total = len(habits)
    completed = sum(int(h["done_today"]) for h in habits)
    recent = db.execute("""
        SELECT completed_on, COUNT(*) AS count FROM habit_logs
        WHERE user_id = %s GROUP BY completed_on ORDER BY completed_on DESC LIMIT 7
    """, (user["id"],)).fetchall()
    db.close()
    return render_template("dashboard.html", user=user, habits=habits, total=total,
                           completed=completed, recent=recent, today=date.today().isoformat())

@app.route("/habits/add", methods=["POST"])
def add_habit():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    if not name:
        flash("Habit name is required.", "error")
    else:
        db = get_db()
        db.execute("INSERT INTO habits (user_id, name, description) VALUES (%s, %s, %s)",
                   (user["id"], name, description))
        db.commit()
        db.close()
        flash("Habit added.", "success")
    return redirect(url_for("dashboard"))

@app.route("/habits/<int:habit_id>/toggle", methods=["POST"])
def toggle_habit(habit_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    today = date.today().isoformat()
    db = get_db()
    habit = db.execute("SELECT id FROM habits WHERE id = %s AND user_id = %s",
                       (habit_id, user["id"])).fetchone()
    if habit:
        log = db.execute("SELECT id FROM habit_logs WHERE habit_id = %s AND completed_on = %s",
                         (habit_id, today)).fetchone()
        if log:
            db.execute("DELETE FROM habit_logs WHERE id = %s", (log["id"],))
            flash("Today's completion was unchecked.", "success")
        else:
            db.execute("INSERT INTO habit_logs (habit_id, user_id, completed_on) VALUES (%s, %s, %s)",
                       (habit_id, user["id"], today))
            flash("Habit marked complete. Great work!", "success")
        db.commit()
    db.close()
    return redirect(url_for("dashboard"))

@app.route("/habits/<int:habit_id>/delete", methods=["POST"])
def delete_habit(habit_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    db = get_db()
    db.execute("DELETE FROM habits WHERE id = %s AND user_id = %s", (habit_id, user["id"]))
    db.commit()
    db.close()
    flash("Habit deleted.", "success")
    return redirect(url_for("dashboard"))

@app.route("/habits/<int:habit_id>/edit", methods=["POST"])
def edit_habit(habit_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    if name:
        db = get_db()
        db.execute("UPDATE habits SET name = %s, description = %s WHERE id = %s AND user_id = %s",
                   (name, description, habit_id, user["id"]))
        db.commit()
        db.close()
        flash("Habit updated.", "success")
    return redirect(url_for("dashboard"))

@app.route("/progress")
def progress():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    start = date.today() - timedelta(days=6)
    db = get_db()
    rows = db.execute("""
        SELECT completed_on, COUNT(*) AS count FROM habit_logs
        WHERE user_id = %s AND completed_on >= %s
        GROUP BY completed_on ORDER BY completed_on
    """, (user["id"], start.isoformat())).fetchall()
    db.close()
    counts = {r["completed_on"]: r["count"] for r in rows}
    days = [{"day": (start + timedelta(days=i)).strftime("%a"),
             "date": (start + timedelta(days=i)).isoformat(),
             "count": counts.get((start + timedelta(days=i)).isoformat(), 0)} for i in range(7)]
    return render_template("progress.html", user=user, days=days)

if __name__ == "__main__":
    app.run(debug=True)
