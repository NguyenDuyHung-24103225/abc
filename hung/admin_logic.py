# admin_logic.py
from models import Medicine, Appointment, Invoice, User
from database import Database
from functools import wraps
from datetime import datetime

db = Database()

def admin_required(func):
    @wraps(func)
    def wrapper(username, *args, **kwargs):
        user = db.fetchone("SELECT * FROM users WHERE username=?", (username,))
        if not user or user['role'] != 'admin':
            raise PermissionError("Chỉ admin mới được phép!")
        return func(username, *args, **kwargs)
    return wrapper


class AdminController:
    @admin_required
    def add_medicine(username, name, quantity, unit_price, expiry_date):
        med = Medicine(name=name, quantity=quantity, unit_price=unit_price, expiry_date=expiry_date)
        med.save()
        return "Thêm thuốc thành công!"

    @admin_required
    def get_all_medicines(username):
        return Medicine.get_all()

    @admin_required
    def delete_medicine(username, med_id):
        med = next((m for m in Medicine.get_all() if m.id == med_id), None)
        if med:
            med.delete()
            return "Xóa thành công!"
        return "Không tìm thấy!"

    @admin_required
    def get_appointments_by_date(username, date_str):
        return Appointment.get_by_date(date_str)

    @admin_required
    def get_revenue_report(username, period="day"):
        today = datetime.now().strftime("%Y-%m-%d")
        this_month = datetime.now().strftime("%Y-%m")
        if period == "day":
            data = Invoice.get_revenue_by_date(today)
            return f"DOANH THU HÔM NAY ({today})\nTổng tiền: {data['total']:,.0f} VNĐ\nSố hóa đơn: {data['count']}"
        else:
            data = Invoice.get_revenue_by_month(this_month)
            return f"DOANH THU THÁNG {this_month}\nTổng tiền: {data['total']:,.0f} VNĐ\nSố hóa đơn: {data['count']}"

    @admin_required
    def add_user(username, new_user: User):
        try:
            new_user.save()
            return "Thêm tài khoản thành công!"
        except:
            return "Tên đăng nhập đã tồn tại!"

    @admin_required
    def delete_user(username, user_id):
        if user_id == 1:
            return "Không thể xóa admin chính!"
        db.execute("DELETE FROM users WHERE id=?", (user_id,))
        return "Xóa thành công!"