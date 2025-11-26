# models.py
from database import Database
from datetime import datetime


class BaseModel:
    db = Database()


class Patient(BaseModel):
    def __init__(self, id=None, name="", phone="", address=""):
        self.id = id
        self.name = name
        self.phone = phone
        self.address = address

    def save(self):
        if self.id:
            self.db.execute("UPDATE patients SET name=?, phone=?, address=? WHERE id=?",
                            (self.name, self.phone, self.address, self.id))
        else:
            self.db.execute("INSERT INTO patients (name, phone, address) VALUES (?, ?, ?)",
                            (self.name, self.phone, self.address))
            self.id = self.db.cursor.lastrowid

    @staticmethod
    def get_all():
        return [Patient(**p) for p in Patient.db.fetch("SELECT * FROM patients")]


class Medicine(BaseModel):
    def __init__(self, id=None, name="", quantity=0, unit_price=0.0, expiry_date=""):
        self.id = id
        self.name = name
        self.quantity = quantity
        self.unit_price = unit_price
        self.expiry_date = expiry_date

    def save(self):
        if self.id:
            self.db.execute("""UPDATE medicines SET name=?, quantity=?, unit_price=?, expiry_date=? WHERE id=?""",
                            (self.name, self.quantity, self.unit_price, self.expiry_date, self.id))
        else:
            self.db.execute("""INSERT INTO medicines (name, quantity, unit_price, expiry_date) VALUES (?, ?, ?, ?)""",
                            (self.name, self.quantity, self.unit_price, self.expiry_date))
            self.id = self.db.cursor.lastrowid

    def delete(self):
        if self.id:
            self.db.execute("DELETE FROM medicines WHERE id=?", (self.id,))

    @staticmethod
    def get_all():
        return [Medicine(**m) for m in Medicine.db.fetch("SELECT * FROM medicines")]


class Appointment(BaseModel):
    @staticmethod
    def get_all():
        rows = Appointment.db.fetch("""
            SELECT a.*, p.name as patient_name 
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id
        """)
        return rows

    @staticmethod
    def get_by_date(date_str):
        rows = Appointment.db.fetch("""
            SELECT a.*, p.name as patient_name 
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id 
            WHERE a.date = ?
            ORDER BY a.time
        """, (date_str,))
        return rows


class Invoice(BaseModel):
    @staticmethod
    def create(patient_id, appointment_id, total_amount):
        Database().execute("""
            INSERT INTO invoices (patient_id, appointment_id, total_amount) 
            VALUES (?, ?, ?)
        """, (patient_id, appointment_id, total_amount))

    @staticmethod
    def get_revenue_by_date(date_str):
        rows = Invoice.db.fetch("""
            SELECT COALESCE(SUM(total_amount), 0) as total, COUNT(*) as count 
            FROM invoices WHERE substr(created_date, 1, 10) = ?
        """, (date_str,))
        return rows[0] if rows else {'total': 0, 'count': 0}

    @staticmethod
    def get_revenue_by_month(year_month):
        rows = Invoice.db.fetch("""
            SELECT COALESCE(SUM(total_amount), 0) as total, COUNT(*) as count 
            FROM invoices WHERE substr(created_date, 1, 7) = ?
        """, (year_month,))
        return rows[0] if rows else {'total': 0, 'count': 0}


class User(BaseModel):
    def __init__(self, id=None, username="", password="", role="user"):
        self.id = id
        self.username = username
        self.password = password
        self.role = role

    def save(self):
        if self.id:
            self.db.execute("UPDATE users SET username=?, password=?, role=? WHERE id=?",
                            (self.username, self.password, self.role, self.id))
        else:
            self.db.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                            (self.username, self.password, self.role))

    @staticmethod
    def get_all():
        return [User(**u) for u in User.db.fetch("SELECT * FROM users")]