# gui.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from admin_logic import AdminController
from models import Medicine, User, Invoice

class AdminGUI:
    def __init__(self, root, username="admin"):
        self.root = root
        self.username = username
        self.root.title("ADMIN - Hệ thống quản lý phòng khám")
        self.root.geometry("1300x800")
        self.root.minsize(1200, 700)
        self.root.configure(bg="#f4f6f9")
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        style = ttk.Style()
        style.theme_use('clam')  # Theme đẹp nhất cho Windows
        style.configure('.', font=('Segoe UI', 10), foreground='#2c3e50')
        style.configure('TLabel', font=('Segoe UI', 10), background='#f4f6f9')
        style.configure('TButton', font=('Segoe UI', 10, 'bold'))
        style.configure('Treeview', font=('Segoe UI', 10), rowheight=25)
        style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'))
        style.map('Treeview', background=[('selected', '#3498db')])

        self.create_medicine_tab()
        self.create_appointment_tab()
        self.create_revenue_tab()
        self.create_user_tab()

    def create_medicine_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Kho Thuốc")

        # Form
        form = ttk.LabelFrame(tab, text="Quản lý thuốc")
        form.pack(padx=20, pady=10, fill='x')

        ttk.Label(form, text="Tên thuốc:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.med_name = ttk.Entry(form, width=30); self.med_name.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Số lượng:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.med_qty = ttk.Entry(form, width=30); self.med_qty.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form, text="Giá:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.med_price = ttk.Entry(form, width=30); self.med_price.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form, text="Hạn dùng:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.med_expiry = ttk.Entry(form, width=30); self.med_expiry.grid(row=3, column=1, padx=5, pady=5)

        btns = ttk.Frame(form)
        btns.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="Thêm thuốc", command=self.add_med).pack(side='left', padx=5)
        ttk.Button(btns, text="Xóa chọn", command=self.del_med).pack(side='left', padx=5)

        # Treeview
        cols = ("id", "name", "quantity", "price", "expiry")
        self.tree_med = ttk.Treeview(tab, columns=cols, show='headings')
        for c, t in zip(cols, ["ID", "Tên thuốc", "SL", "Giá", "Hạn dùng"]):
            self.tree_med.heading(c, text=t)
            self.tree_med.column(c, width=150)
        self.tree_med.pack(fill='both', expand=True, padx=20, pady=10)
        self.load_medicines()

    def create_appointment_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Lịch Hẹn")

        top = ttk.Frame(tab)
        top.pack(pady=10)
        ttk.Label(top, text="Ngày (YYYY-MM-DD):").pack(side='left', padx=5)
        self.date_entry = ttk.Entry(top, width=15)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.pack(side='left', padx=5)
        ttk.Button(top, text="Tải lịch", command=self.load_appointments).pack(side='left', padx=5)

        cols = ("id", "patient_name", "date", "time", "reason")
        self.tree_app = ttk.Treeview(tab, columns=cols, show='headings')
        for c, t in zip(cols, ["ID", "Bệnh nhân", "Ngày", "Giờ", "Lý do"]):
            self.tree_app.heading(c, text=t)
            self.tree_app.column(c, width=180)
        self.tree_app.pack(fill='both', expand=True, padx=20, pady=10)
        self.load_appointments()

    def create_revenue_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Doanh Thu")

        btn_frame = ttk.Frame(tab)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Hôm nay", command=lambda: self.show_revenue("day")).pack(side='left', padx=30)
        ttk.Button(btn_frame, text="Tháng này", command=lambda: self.show_revenue("month")).pack(side='left', padx=30)

        self.txt_revenue = tk.Text(tab, height=20, font=("Consolas", 14), bg="#2c3e50", fg="#00ff00")
        self.txt_revenue.pack(padx=30, pady=20, fill='both', expand=True)
        self.show_revenue("day")

    def create_user_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Quản lý Tài khoản")

        form = ttk.LabelFrame(tab, text="Thêm tài khoản")
        form.pack(padx=20, pady=10, fill='x')

        ttk.Label(form, text="Username:").grid(row=0, column=0, padx=10, pady=5)
        self.u_entry = ttk.Entry(form, width=30); self.u_entry.grid(row=0, column=1, padx=10)
        ttk.Label(form, text="Password:").grid(row=1, column=0, padx=10, pady=5)
        self.p_entry = ttk.Entry(form, width=30, show="*"); self.p_entry.grid(row=1, column=1, padx=10)
        ttk.Label(form, text="Vai trò:").grid(row=2, column=0, padx=10, pady=5)
        self.role_var = tk.StringVar(value="user")
        ttk.Combobox(form, textvariable=self.role_var, values=["user","doctor", "admin"], width=27).grid(row=2, column=1, padx=10)
        ttk.Button(form, text="Thêm", command=self.add_user).grid(row=3, column=0, columnspan=2, pady=10)

        cols = ("id", "username", "role")
        self.tree_user = ttk.Treeview(tab, columns=cols, show='headings', height=18)
        self.tree_user.heading("id", text="ID")
        self.tree_user.heading("username", text="Tên đăng nhập")
        self.tree_user.heading("role", text="Vai trò")
        self.tree_user.column("id", width=80, anchor='center')
        self.tree_user.column("username", width=250, anchor='w')
        self.tree_user.column("role", width=150, anchor='center')
        self.tree_user.pack(padx=25, fill='both', expand=True, pady=10)
        
        del_btn = ttk.Button(tab, text="   Xóa tài khoản đã chọn   ", command=self.del_user)
        del_btn.pack(pady=8)

        self.load_users()

    # ================== HÀM HỖ TRỢ ==================
    def load_medicines(self):
        for i in self.tree_med.get_children():
            self.tree_med.delete(i)
        for m in AdminController.get_all_medicines(self.username):
            self.tree_med.insert('', 'end', values=(m.id, m.name, m.quantity, m.unit_price, m.expiry_date))

    def add_med(self):
        try:
            AdminController.add_medicine(self.username,
                self.med_name.get(), int(self.med_qty.get()),
                float(self.med_price.get()), self.med_expiry.get())
            messagebox.showinfo("OK", "Thêm thuốc thành công!")
            self.load_medicines()
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def del_med(self):
        sel = self.tree_med.selection()
        if sel and messagebox.askyesno("Xác nhận", "Xóa thuốc này?"):
            med_id = self.tree_med.item(sel[0])['values'][0]
            messagebox.showinfo("Kết quả", AdminController.delete_medicine(self.username, med_id))
            self.load_medicines()

    def load_appointments(self):
        for i in self.tree_app.get_children():
            self.tree_app.delete(i)
        date = self.date_entry.get()
        apps = AdminController.get_appointments_by_date(self.username, date)
        for a in apps:
            self.tree_app.insert('', 'end', values=(a['id'], a['patient_name'], a['date'], a['time'], a['reason']))

    def show_revenue(self, period):
        report = AdminController.get_revenue_report(self.username, period)
        self.txt_revenue.delete(1.0, tk.END)
        self.txt_revenue.insert(tk.END, report)

    def load_users(self):
        for i in self.tree_user.get_children():
            self.tree_user.delete(i)
        for u in User.get_all():
            self.tree_user.insert('', 'end', values=(u.id, u.username, u.role))

    def add_user(self):
        from models import User
        user = User(username=self.u_entry.get(), password=self.p_entry.get(), role=self.role_var.get())
        msg = AdminController.add_user(self.username, user)
        messagebox.showinfo("Kết quả", msg)
        if "thành công" in msg:
            self.load_users()

    def del_user(self):
        sel = self.tree_user.selection()
        if sel and messagebox.askyesno("Xác nhận", "Xóa tài khoản này?"):
            uid = self.tree_user.item(sel[0])['values'][0]
            msg = AdminController.delete_user(self.username, uid)
            messagebox.showinfo("Kết quả", msg)
            self.load_users()