# database.py
import sqlite3
from typing import List, Dict, Any


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._conn = sqlite3.connect('database.db', check_same_thread=False)
            cls._instance._cursor = cls._instance._conn.cursor()
            cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        c = self._cursor
        conn = self._conn

        c.execute('''CREATE TABLE IF NOT EXISTS patients (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        phone TEXT,
                        address TEXT)''')

        c.execute('''CREATE TABLE IF NOT EXISTS appointments (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        patient_id INTEGER,
                        date TEXT,
                        time TEXT,
                        reason TEXT,
                        FOREIGN KEY(patient_id) REFERENCES patients(id))''')

        c.execute('''CREATE TABLE IF NOT EXISTS medicines (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        quantity INTEGER DEFAULT 0,
                        unit_price REAL DEFAULT 0.0,
                        expiry_date TEXT)''')

        c.execute('''CREATE TABLE IF NOT EXISTS invoices (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        patient_id INTEGER,
                        appointment_id INTEGER,
                        total_amount REAL DEFAULT 0.0,
                        created_date TEXT DEFAULT (datetime('now')))''')

        c.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        role TEXT DEFAULT 'user')''')

        # Admin mặc định
        c.execute('INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)',
                  ('admin', 'admin123', 'admin'))

        conn.commit()

    def execute(self, query: str, params: tuple = ()):
        self._cursor.execute(query, params)
        self._conn.commit()

    def fetch(self, query: str, params: tuple = ()) -> List[Dict]:
        self._cursor.execute(query, params)
        columns = [desc[0] for desc in self._cursor.description]
        return [dict(zip(columns, row)) for row in self._cursor.fetchall()]

    def fetchone(self, query: str, params: tuple = ()) -> Dict | None:
        self._cursor.execute(query, params)
        row = self._cursor.fetchone()
        if row:
            columns = [desc[0] for desc in self._cursor.description]
            return dict(zip(columns, row))
        return None

    @property
    def conn(self):
        return self._conn

    @property
    def cursor(self):
        return self._cursor