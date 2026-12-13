import os
import sqlite3
from dotenv import load_dotenv
load_dotenv()

DB_TYPE = os.getenv("DB_TYPE", "sqlite").lower()
SQLITE_PATH = os.getenv("SQLITE_PATH", "habit_tracker.db")

def get_db():
    if DB_TYPE == "mysql":
        import pymysql
        from pymysql.cursors import DictCursor
        return pymysql.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "habit_tracker"),
            cursorclass=DictCursor,
            autocommit=False
        )
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return SQLiteWrapper(conn)

class SQLiteWrapper:
    """Small adapter so the app can use the same %s placeholders for SQLite/MySQL."""
    def __init__(self, conn):
        self.conn = conn
    def execute(self, sql, params=()):
        sql = sql.replace("%s", "?")
        return self.conn.execute(sql, params)
    def cursor(self):
        return SQLiteCursor(self.conn.cursor())
    def commit(self):
        self.conn.commit()
    def close(self):
        self.conn.close()

class SQLiteCursor:
    def __init__(self, cursor):
        self.cursor = cursor
    def execute(self, sql, params=()):
        self.cursor.execute(sql.replace("%s", "?"), params)
        return self
    @property
    def lastrowid(self):
        return self.cursor.lastrowid

def init_db():
    if DB_TYPE == "mysql":
        import pymysql
        connection = pymysql.connect(host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""),
            charset="utf8mb4", autocommit=True)
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{os.getenv('DB_NAME', 'habit_tracker')}`")
        connection.close()
        db = get_db()
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL,
            email VARCHAR(190) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("""CREATE TABLE IF NOT EXISTS habits (
            id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL,
            name VARCHAR(120) NOT NULL, description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
        db.execute("""CREATE TABLE IF NOT EXISTS habit_logs (
            id INT AUTO_INCREMENT PRIMARY KEY, habit_id INT NOT NULL, user_id INT NOT NULL,
            completed_on DATE NOT NULL,
            UNIQUE KEY unique_habit_day (habit_id, completed_on),
            FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
        db.close()
    else:
        db = get_db()
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("""CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            name TEXT NOT NULL, description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
        db.execute("""CREATE TABLE IF NOT EXISTS habit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, habit_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL, completed_on TEXT NOT NULL,
            UNIQUE (habit_id, completed_on),
            FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
        db.commit()
        db.close()
