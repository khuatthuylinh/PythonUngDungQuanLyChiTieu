import tkinter as tk
from sklearn.linear_model import LinearRegression
from tkinter import messagebox, ttk
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from database import get_connection, init_database, check_login, register_user, get_all_users, delete_user
import matplotlib.pyplot as plt
from tkcalendar import DateEntry
from datetime import datetime

CATEGORIES = ["Ăn uống", "Đi lại", "Học tập", "Giải trí", "Mua sắm", "Khác"]
CATEGORY_COLORS = {
    "Ăn uống": "#FFB6C1",
    "Đi lại": "#B0E0E6",
    "Học tập": "#DDA0DD",
    "Giải trí": "#F0E68C",
    "Mua sắm": "#98D8C8",
    "Khác": "#FFDAB9"
}

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_SUBTITLE = ("Segoe UI", 12, "bold")
FONT_NORMAL = ("Segoe UI", 11)
FONT_SMALL = ("Segoe UI", 9)

# Biến toàn cục lưu UserID và username của người dùng hiện tại
current_user_id = None
current_username = None
selected_category = None
editing_expense_id = None

# ======== HÀM TIỆN ÍCH ========
def format_currency(amount):
    """Format số tiền với dấu chấm phân cách, chỉ lấy đến hàng đơn vị"""
    if amount is None:
        return "0"
    try:
        amount_int = int(float(amount))
        return f"{amount_int:,}".replace(",", ".")
    except:
        return "0"

def parse_currency(text):
    """Chuyển đổi text có dấu chấm về số"""
    if not text:
        return 0
    try:
        # Loại bỏ dấu chấm phân cách
        text = text.replace(".", "")
        return float(text)
    except:
        return 0


# ======== CHỨC NĂNG ĐĂNG NHẬP ========
def create_rounded_button(parent, text, command, bg_color, fg_color="white", width=200, height=50):
    btn = tk.Button(parent, text=text, command=command, bg=bg_color, fg=fg_color,
                    font=FONT_SUBTITLE, width=width, height=height,
                    relief=tk.FLAT, cursor="hand2", bd=0,
                    activebackground=bg_color, activeforeground=fg_color)
    return btn


def show_login():
    for widget in root.winfo_children():
        widget.destroy()

    root.title("Đăng nhập - Quản lý chi tiêu cá nhân")
    root.geometry("500x400")
    root.resizable(False, False)
    root.configure(bg="#F5F5F5")

    # Căn giữa cửa sổ
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (500 // 2)
    y = (root.winfo_screenheight() // 2) - (400 // 2)
    root.geometry(f"500x400+{x}+{y}")

    # Frame chính
    frame_login = tk.Frame(root, bg="#F5F5F5")
    frame_login.pack(expand=True)

    tk.Label(frame_login, text="Login", font=FONT_TITLE, bg="#F5F5F5", fg="#333333").pack(pady=(20, 30))

    # Tên đăng nhập
    tk.Label(frame_login, text="Tên đăng nhập:", font=FONT_NORMAL, bg="#F5F5F5", fg="#555555").pack(anchor="w", padx=80,
                                                                                                    pady=(0, 5))
    entry_username = tk.Entry(frame_login, width=30, font=FONT_NORMAL, relief=tk.FLAT, bd=3,
                              highlightthickness=1, highlightbackground="#DDD", highlightcolor="#98D8C8")
    entry_username.pack(pady=(0, 15))
    entry_username.focus()

    # Mật khẩu
    tk.Label(frame_login, text="Mật khẩu:", font=FONT_NORMAL, bg="#F5F5F5", fg="#555555").pack(anchor="w", padx=80,
                                                                                               pady=(0, 5))

    # Frame cho mật khẩu và nút hiển thị
    password_frame = tk.Frame(frame_login, bg="#F5F5F5")
    password_frame.pack(pady=(0, 20))

    entry_password = tk.Entry(password_frame, width=27, font=FONT_NORMAL, show="•", relief=tk.FLAT, bd=3,
                              highlightthickness=1, highlightbackground="#DDD", highlightcolor="#98D8C8")
    entry_password.pack(side=tk.LEFT, padx=(0, 5))

    # Biến để theo dõi trạng thái hiển thị mật khẩu
    password_visible = tk.BooleanVar(value=False)

    def toggle_password():
        if password_visible.get():
            # Ẩn mật khẩu
            entry_password.config(show="•")
            btn_show_password.config(text="😎")
        else:
            # Hiển thị mật khẩu
            entry_password.config(show="")
            btn_show_password.config(text="😵")
        password_visible.set(not password_visible.get())

    # Nút hiển thị mật khẩu
    btn_show_password = tk.Button(password_frame, text="😎", command=toggle_password,
                                  font=("Segoe UI", 11), bg="#E0E0E0", fg="#555555",
                                  relief=tk.FLAT, width=2, height=1,
                                  activebackground="#D0D0D0", activeforeground="#333333")
    btn_show_password.pack(side=tk.LEFT)

    # ====== HÀM XỬ LÝ ======
    def login():
        global current_user_id, current_username
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!")
            return

        user_id = check_login(username, password)
        if user_id:
            current_user_id = user_id
            current_username = username
            messagebox.showinfo("Thành công", f"Đăng nhập thành công!\nXin chào, {username}!")
            show_home_page()
        else:
            messagebox.showerror("Lỗi đăng nhập", "Tên đăng nhập hoặc mật khẩu không đúng!")

    def register():
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!")
            return
        if len(password) < 4:
            messagebox.showwarning("Mật khẩu yếu", "Mật khẩu phải có ít nhất 4 ký tự!")
            return

        if register_user(username, password):
            messagebox.showinfo("Thành công", "Đăng ký thành công! Vui lòng đăng nhập.")
            entry_password.delete(0, tk.END)
        else:
            messagebox.showerror("Lỗi đăng ký", "Tên đăng nhập đã tồn tại!")

    # ====== Hai nút đăng nhập & đăng ký ======
    frame_buttons = tk.Frame(frame_login, bg="#F5F5F5")
    frame_buttons.pack(pady=15)

    def style_button(btn, bg, fg, border, hover_bg):
        btn.configure(
            bg=bg,
            fg=fg,
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            bd=0,
            width=12,
            height=1,
            highlightthickness=1,
            highlightbackground=border,
            cursor="hand2",
            activebackground=hover_bg,
            activeforeground="#FFFFFF"
        )

    # Tạo nút
    btn_login = tk.Button(frame_buttons, text="Đăng nhập", command=login)
    btn_register = tk.Button(frame_buttons, text="Đăng ký", command=register)

    # Gán style
    style_button(btn_login, bg="#4FC3A1", fg="#FFFFFF", border="#3CA48A", hover_bg="#3CA48A")
    style_button(btn_register, bg="#D8B4E2", fg="#FFFFFF", border="#B685C5", hover_bg="#B685C5")

    # Hiệu ứng bo góc
    btn_login.configure(font=("Segoe UI", 11, "bold"), relief="flat")
    btn_register.configure(font=("Segoe UI", 11, "bold"), relief="flat")

    # Đặt ngang hàng
    btn_login.grid(row=0, column=0, padx=10)
    btn_register.grid(row=0, column=1, padx=10)


# ======== CHỨC NĂNG CHÍNH ========
def them_chi_tieu():
    global selected_category, editing_expense_id
    ngay_obj = entry_ngay.get_date()
    ngay = ngay_obj.strftime("%Y-%m-%d")
    danh_muc = selected_category
    so_tien_text = entry_sotien.get().strip()
    ghi_chu = entry_ghichu.get().strip()

    if not danh_muc or not so_tien_text:
        messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ thông tin (danh mục & số tiền)!")
        return

    try:
        so_tien = parse_currency(so_tien_text)
    except ValueError:
        messagebox.showerror("Lỗi", "Số tiền phải là số hợp lệ!")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()

        if editing_expense_id:  # Nếu đang ở chế độ sửa
            # Kiểm tra quyền sở hữu trước khi sửa
            cursor.execute("SELECT UserID FROM ChiTieu WHERE ID = %s", (editing_expense_id,))
            result = cursor.fetchone()
            if result and result[0] == current_user_id:
                cursor.execute("""
                    UPDATE ChiTieu 
                    SET Ngay = %s, Danh_muc = %s, So_tien = %s, Ghi_chu = %s 
                    WHERE ID = %s
                    
                """, (ngay, danh_muc, so_tien, ghi_chu, editing_expense_id))
                conn.commit()
                messagebox.showinfo("Thành công", "Đã cập nhật chi tiêu!")
            else:
                messagebox.showerror("Lỗi", "Không thể sửa chi tiêu này!")
        else:  # Thêm mới
            cursor.execute("INSERT INTO ChiTieu (Ngay, Danh_muc, So_tien, Ghi_chu, UserID) VALUES (%s, %s, %s, %s, %s)",
                           (ngay, danh_muc, so_tien, ghi_chu, current_user_id))
            conn.commit()
            messagebox.showinfo("Thành công", "Đã thêm chi tiêu!")

        conn.close()

        # Reset form
        entry_sotien.delete(0, tk.END)
        entry_ghichu.delete(0, tk.END)
        selected_category = None
        editing_expense_id = None

        # Reset màu nút danh mục
        if 'category_buttons' in globals():
            for btn_text, btn in category_buttons.items():
                btn.configure(bg=CATEGORY_COLORS.get(btn_text, "#FFFFFF"), fg="#333333", relief=tk.RAISED)

        # Đóng cửa sổ nếu đang ở chế độ sửa
        if 'add_window' in globals() and editing_expense_id is None:
            add_window.destroy()

    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Có lỗi khi ghi vào cơ sở dữ liệu:\n{e}")

def hien_thi_du_lieu(ngay=None, thang=None, nam=None):
    """Hiển thị dữ liệu, có thể lọc theo ngày, tháng, năm"""
    for row in tree.get_children():
        tree.delete(row)

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT ID, Ngay, Danh_muc, So_tien, Ghi_chu FROM ChiTieu WHERE UserID = %s"
        params = [current_user_id]

        if ngay:
            query += " AND Ngay = %s"
            params.append(ngay)
        elif thang and nam:
            query += " AND MONTH(Ngay) = %s AND YEAR(Ngay) = %s"
            params.extend([thang, nam])
        elif nam:
            query += " AND YEAR(Ngay) = %s"
            params.append(nam)

        query += " ORDER BY Ngay DESC, ID DESC"
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()

        for r in rows:
            # Format số tiền
            formatted_row = list(r)
            formatted_row[3] = format_currency(r[3])
            tree.insert("", tk.END, values=formatted_row)

    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Có lỗi khi đọc dữ liệu:\n{e}")

def xoa_chi_tieu():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Chưa chọn", "Vui lòng chọn một dòng để xóa.")
        return

    item = tree.item(selected[0])
    record_id = item['values'][0]

    if not messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa chi tiêu ID = {record_id}?"):
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        # Kiểm tra xem chi tiêu có thuộc về user hiện tại không
        cursor.execute("SELECT UserID FROM ChiTieu WHERE ID = %s", (record_id,))
        result = cursor.fetchone()
        if result and result[0] == current_user_id:
            cursor.execute("DELETE FROM ChiTieu WHERE ID = %s", (record_id,))
            conn.commit()
            messagebox.showinfo("Thành công", "Đã xóa chi tiêu.")
            hien_thi_du_lieu()
        else:
            messagebox.showerror("Lỗi", "Không thể xóa chi tiêu này!")
        conn.close()
    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Không thể xóa dữ liệu:\n{e}")


def sua_chi_tieu():
    """Chức năng sửa chi tiêu"""
    global editing_expense_id

    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Chưa chọn", "Vui lòng chọn một dòng để sửa.")
        return

    item = tree.item(selected[0])
    record_id = item['values'][0]

    # Kiểm tra quyền sở hữu
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM ChiTieu WHERE ID = %s", (record_id,))
        result = cursor.fetchone()
        conn.close()

        if not result or result[0] != current_user_id:
            messagebox.showerror("Lỗi", "Không thể sửa chi tiêu này!")
            return
    except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể kiểm tra quyền sở hữu: {e}")
        return

    # Lấy thông tin chi tiêu để điền vào form
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Ngay, Danh_muc, So_tien, Ghi_chu FROM ChiTieu WHERE ID = %s", (record_id,))
        expense_data = cursor.fetchone()
        conn.close()

        if expense_data:
            editing_expense_id = record_id

            ngay_str = expense_data[0].strftime("%Y-%m-%d")  # Chuyển datetime.date thành string
            expense_data_processed = (ngay_str, expense_data[1], expense_data[2], expense_data[3])

            show_add_expense_window(expense_data_processed)  # Truyền dữ liệu đã xử lý vào form

    except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể lấy thông tin chi tiêu: {e}")

def ve_bieu_do():
    """Hiển thị menu chọn loại biểu đồ"""
    choice_window = tk.Toplevel(root)
    choice_window.title("Chọn loại biểu đồ")
    choice_window.geometry("400x200")
    choice_window.transient(root)
    choice_window.grab_set()
    choice_window.resizable(False, False)

    # Căn giữa cửa sổ
    choice_window.update_idletasks()
    x = (choice_window.winfo_screenwidth() // 2) - (400 // 2)
    y = (choice_window.winfo_screenheight() // 2) - (200 // 2)
    choice_window.geometry(f"400x200+{x}+{y}")

    frame = tk.Frame(choice_window, padx=20, pady=20)
    frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(frame, text="Chọn loại biểu đồ:", font=("Arial", 12, "bold")).pack(pady=(0, 20))

    tk.Button(frame, text="Biểu đồ tròn (Tổng theo danh mục)",
              command=lambda: [choice_window.destroy(), ve_bieu_do_tron()],
              width=40, height=2).pack(pady=5)

    tk.Button(frame, text="Biểu đồ cột và đường (Xu hướng theo tháng)",
              command=lambda: [choice_window.destroy(), ve_bieu_do_xu_huong()],
              width=40, height=2).pack(pady=5)


def ve_bieu_do_tron():
    """Biểu đồ tròn tổng theo danh mục"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Danh_muc, SUM(So_tien) FROM ChiTieu WHERE UserID = %s GROUP BY Danh_muc",
                       (current_user_id,))
        data = cursor.fetchall()
        conn.close()
    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Có lỗi khi lấy dữ liệu biểu đồ:\n{e}")
        return

    if not data:
        messagebox.showinfo("Thông báo", "Chưa có dữ liệu để hiển thị biểu đồ.")
        return

    danh_mucs = [row[0] if row[0] else "Khác" for row in data]
    tong_tien = [float(row[1] or 0) for row in data]

    plt.figure(figsize=(6, 6))
    plt.pie(tong_tien, labels=danh_mucs, autopct='%1.1f%%')
    plt.title("Biểu đồ chi tiêu theo danh mục")

    plt.gcf().canvas.manager.window.attributes('-topmost', 1)
    plt.gcf().canvas.manager.window.attributes('-topmost', 0)
    plt.show()

def ve_bieu_do_xu_huong():
    """Hiển thị cửa sổ chọn danh mục để xem biểu đồ xu hướng"""
    # Lấy danh sách danh mục có dữ liệu
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT Danh_muc FROM ChiTieu WHERE UserID = %s ORDER BY Danh_muc",
                       (current_user_id,))
        categories = [row[0] if row[0] else "Khác" for row in cursor.fetchall()]
        conn.close()

        if not categories:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu để hiển thị biểu đồ.")
            return
    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Có lỗi khi lấy dữ liệu:\n{e}")
        return

    # Tạo cửa sổ chọn danh mục
    select_window = tk.Toplevel(root)
    select_window.title("Chọn danh mục xem xu hướng")
    select_window.geometry("400x250")
    select_window.transient(root)
    select_window.grab_set()
    select_window.resizable(False, False)

    # Căn giữa cửa sổ
    select_window.update_idletasks()
    x = (select_window.winfo_screenwidth() // 2) - (400 // 2)
    y = (select_window.winfo_screenheight() // 2) - (250 // 2)
    select_window.geometry(f"400x250+{x}+{y}")

    frame = tk.Frame(select_window, padx=20, pady=20)
    frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(frame, text="Chọn danh mục:", font=("Arial", 12, "bold")).pack(pady=(0, 10))

    selected_category = tk.StringVar()
    selected_category.set(categories[0])

    combo_category = ttk.Combobox(frame, textvariable=selected_category, values=categories,
                                  state="readonly", width=30)
    combo_category.pack(pady=10)

    tk.Button(frame, text="Xem tất cả danh mục",
              command=lambda: [select_window.destroy(), ve_bieu_do_col_line(None)],
              width=30, height=2).pack(pady=5)

    tk.Button(frame, text="Xem danh mục đã chọn",
              command=lambda: [select_window.destroy(), ve_bieu_do_col_line(selected_category.get())],
              width=30, height=2).pack(pady=5)


def ve_bieu_do_col_line(danh_muc=None):
    """Vẽ biểu đồ cột và đường thể hiện xu hướng tiêu dùng theo tháng"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        if danh_muc:
            query = """
                SELECT YEAR(Ngay) as Nam, MONTH(Ngay) as Thang, SUM(So_tien) as Tong_tien
                FROM ChiTieu 
                WHERE UserID = %s AND Danh_muc = %s
                GROUP BY YEAR(Ngay), MONTH(Ngay)
                ORDER BY YEAR(Ngay), MONTH(Ngay)
            """
            cursor.execute(query, (current_user_id, danh_muc))
            title = f"Xu hướng chi tiêu - {danh_muc}"
        else:
            query = """
                SELECT YEAR(Ngay) as Nam, MONTH(Ngay) as Thang, Danh_muc, SUM(So_tien) as Tong_tien
                FROM ChiTieu 
                WHERE UserID = %s
                GROUP BY YEAR(Ngay), MONTH(Ngay), Danh_muc
                ORDER BY YEAR(Ngay), MONTH(Ngay), Danh_muc
            """
            cursor.execute(query, (current_user_id,))
            title = "Xu hướng chi tiêu - Tất cả danh mục"

        data = cursor.fetchall()
        conn.close()

        if not data:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu để hiển thị biểu đồ.")
            return

        # Tạo cửa sổ Tkinter mới cho biểu đồ
        chart_window = tk.Toplevel(root)
        chart_window.title(title)
        chart_window.geometry("900x700")
        chart_window.transient(root)
        chart_window.grab_set()

        # Đảm bảo cửa sổ hiển thị trên cùng
        chart_window.attributes('-topmost', 1)
        chart_window.focus_force()

        # Tạo frame chứa biểu đồ
        frame = tk.Frame(chart_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tạo Figure và đưa vào Tkinter
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

        if danh_muc:
            fig, ax = plt.subplots(figsize=(10, 6))

            # Xử lý dữ liệu
            thang_nam = [f"{int(row[1]):02d}/{int(row[0])}" for row in data]
            tong_tien = [float(row[2]) for row in data]

            # Biểu đồ cột
            bars = ax.bar(thang_nam, tong_tien, color='steelblue', alpha=0.7, label='Chi tiêu')
            ax.plot(thang_nam, tong_tien, color='red', marker='o', linewidth=2, markersize=8, label='Xu hướng')
            ax.set_xlabel('Tháng/Năm', fontsize=10)
            ax.set_ylabel('Số tiền (VNĐ)', fontsize=10)
            ax.set_title(title, fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            plt.xticks(rotation=45, ha='right')

            # Thêm giá trị trên cột
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                        f'{height:,.0f}',
                        ha='center', va='bottom', fontsize=8)

        else:
            fig, ax = plt.subplots(figsize=(12, 7))

            # Xử lý dữ liệu nhiều danh mục
            data_dict = {}
            all_months = set()

            for row in data:
                nam, thang, danh_muc_item, tong_tien = row
                month_key = f"{int(thang):02d}/{int(nam)}"
                all_months.add(month_key)

                if danh_muc_item not in data_dict:
                    data_dict[danh_muc_item] = {}
                data_dict[danh_muc_item][month_key] = float(tong_tien)

            # Sắp xếp tháng
            def sort_key(month_str):
                parts = month_str.split('/')
                return (int(parts[1]), int(parts[0]))

            sorted_months = sorted(all_months, key=sort_key)

            # Vẽ biểu đồ
            colors = plt.cm.tab10(range(len(data_dict)))
            x = range(len(sorted_months))
            width = 0.8 / len(data_dict)

            for idx, (danh_muc_item, color) in enumerate(zip(data_dict.keys(), colors)):
                values = [data_dict[danh_muc_item].get(month, 0) for month in sorted_months]
                offset = (idx - len(data_dict) / 2 + 0.5) * width
                ax.bar([i + offset for i in x], values, width, color=color, alpha=0.7)

            for idx, (danh_muc_item, color) in enumerate(zip(data_dict.keys(), colors)):
                values = [data_dict[danh_muc_item].get(month, 0) for month in sorted_months]
                ax.plot(x, values, color=color, marker='o', linewidth=2,
                        markersize=6, label=danh_muc_item, linestyle='--')

            ax.set_xlabel('Tháng/Năm', fontsize=10)
            ax.set_ylabel('Số tiền (VNĐ)', fontsize=10)
            ax.set_title(title, fontsize=14, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(sorted_months, rotation=45, ha='right')
            ax.legend(loc='upper left')
            ax.grid(True, alpha=0.3)

        plt.tight_layout()

        # Embed vào Tkinter
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Thêm toolbar (có nút đóng trên toolbar rồi)
        toolbar = NavigationToolbar2Tk(canvas, frame)
        toolbar.update()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Reset topmost sau khi hiển thị
        chart_window.attributes('-topmost', 0)

    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Có lỗi khi lấy dữ liệu biểu đồ:\n{e}")

def select_category(category, category_buttons):
    """Xử lý khi chọn danh mục chi tiêu"""
    global selected_category
    selected_category = category  # Lưu lại danh mục đã chọn

    # Đặt lại màu cho tất cả nút
    for cat, btn in category_buttons.items():
        btn.configure(bg=CATEGORY_COLORS.get(cat, "#FFFFFF"), fg="#333333", relief=tk.RAISED)

    # Tô sáng nút được chọn
    category_buttons[category].configure(bg="#4FC3A1", fg="white", relief=tk.SUNKEN)


def show_add_expense_window(expense_data=None):
    """Hiển thị cửa sổ thêm/sửa chi tiêu riêng biệt"""
    global entry_ngay, entry_sotien, entry_ghichu, selected_category, category_buttons, editing_expense_id, add_window

    add_window = tk.Toplevel(root)

    # Thiết lập tiêu đề dựa trên chế độ
    if expense_data:
        add_window.title("Sửa chi tiêu")
        window_title = "✏️ SỬA CHI TIÊU"
        button_text = "💾 Cập nhật chi tiêu"
    else:
        add_window.title("Thêm chi tiêu")
        window_title = "➕ THÊM CHI TIÊU"
        button_text = "➕ Thêm chi tiêu"
        editing_expense_id = None

    add_window.geometry("600x700")
    add_window.configure(bg="#F8F9FA")
    add_window.transient(root)
    add_window.grab_set()
    add_window.resizable(True, True)

    # Căn giữa cửa sổ
    add_window.update_idletasks()
    x = (add_window.winfo_screenwidth() // 2) - (600 // 2)
    y = (add_window.winfo_screenheight() // 2) - (700 // 2)
    add_window.geometry(f"600x700+{x}+{y}")

    # Tiêu đề
    tk.Label(add_window, text=window_title, font=FONT_TITLE, bg="#F8F9FA", fg="#333333").pack(pady=(20, 30))

    # Frame chính
    main_frame = tk.Frame(add_window, bg="#F8F9FA")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)

    # ==== CHỌN NGÀY ====
    date_frame = tk.LabelFrame(main_frame, text="📅 Chọn ngày", font=FONT_SUBTITLE,
                               bg="#FFFFFF", fg="#333333", padx=15, pady=10)
    date_frame.pack(fill=tk.X, pady=(0, 15))

    # Tạo DateEntry với maxdate là ngày hôm nay
    entry_ngay = DateEntry(date_frame,
                           date_pattern='yyyy-mm-dd',
                           font=FONT_NORMAL,
                           width=20,
                           maxdate=datetime.now().date())
    entry_ngay.pack(pady=5)

    # ==== CHỌN DANH MỤC ====
    category_frame = tk.LabelFrame(main_frame, text="🗂️ Chọn danh mục", font=FONT_SUBTITLE,
                                   bg="#FFFFFF", fg="#333333", padx=15, pady=10)
    category_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

    btn_container = tk.Frame(category_frame, bg="#FFFFFF")
    btn_container.pack(fill=tk.BOTH, expand=True, pady=10)

    category_buttons = {}
    total_cols = 3
    for i, category in enumerate(CATEGORIES):
        btn = tk.Button(
            btn_container,
            text=category,
            font=FONT_NORMAL,
            bg=CATEGORY_COLORS.get(category, "#FFFFFF"),
            fg="#333333",
            relief=tk.RAISED,
            bd=1,
            padx=20,
            pady=10,
            cursor="hand2",
            activebackground="#333333",
            activeforeground="#FFFFFF",
            command=lambda c=category: select_category(c, category_buttons)
        )
        btn.grid(row=i // total_cols, column=i % total_cols, padx=10, pady=10, sticky="nsew")
        category_buttons[category] = btn

    for j in range(total_cols):
        btn_container.columnconfigure(j, weight=1)

    # ==== SỐ TIỀN ====
    amount_frame = tk.LabelFrame(main_frame, text="💰 Nhập số tiền", font=FONT_SUBTITLE,
                                 bg="#FFFFFF", fg="#333333", padx=15, pady=10)
    amount_frame.pack(fill=tk.X, pady=(0, 15))

    entry_sotien = tk.Entry(amount_frame, font=FONT_NORMAL, justify="right")
    entry_sotien.pack(fill=tk.X, padx=10, pady=5)

    def on_amount_change(event):
        raw = entry_sotien.get().replace(".", "")
        if not raw:
            return
        if raw.isdigit():
            caret = entry_sotien.index(tk.INSERT)
            formatted = format_currency(raw)
            entry_sotien.delete(0, tk.END)
            entry_sotien.insert(0, formatted)
            entry_sotien.icursor(min(caret, len(formatted)))

    entry_sotien.bind("<KeyRelease>", on_amount_change)

    # ==== GHI CHÚ ====
    note_frame = tk.LabelFrame(main_frame, text="📝 Ghi chú", font=FONT_SUBTITLE,
                               bg="#FFFFFF", fg="#333333", padx=15, pady=10)
    note_frame.pack(fill=tk.X, pady=(0, 15))

    entry_ghichu = tk.Entry(note_frame, font=FONT_NORMAL)
    entry_ghichu.pack(fill=tk.X, padx=10, pady=5)

    # ==== NÚT CHÍNH ====
    btn_add = tk.Button(
        main_frame,
        text=button_text,
        command=lambda: [them_chi_tieu(), add_window.destroy() if not editing_expense_id else None],
        bg="#4FC3A1",
        fg="white",
        font=FONT_SUBTITLE,
        relief=tk.FLAT,
        cursor="hand2",
        padx=15,
        pady=10
    )
    btn_add.pack(pady=20, ipadx=10)

    # ==== ĐIỀN DỮ LIỆU NẾU ĐANG SỬA ====
    if expense_data:
        ngay, danh_muc, so_tien, ghi_chu = expense_data

        # Điền ngày
        entry_ngay.set_date(datetime.strptime(ngay, "%Y-%m-%d"))

        # Điền danh mục
        if danh_muc in category_buttons:
            select_category(danh_muc, category_buttons)

        # Điền số tiền
        entry_sotien.delete(0, tk.END)
        entry_sotien.insert(0, format_currency(so_tien))

        # Điền ghi chú
        entry_ghichu.delete(0, tk.END)
        if ghi_chu:
            entry_ghichu.insert(0, ghi_chu)


def show_view_expense_window():
    """Hiển thị cửa sổ xem chi tiêu riêng biệt"""
    global tree, filter_ngay, filter_thang, filter_nam

    view_window = tk.Toplevel(root)
    view_window.title("Xem chi tiêu")
    view_window.geometry("1000x600")
    view_window.configure(bg="#F5F5F5")
    view_window.transient(root)
    view_window.grab_set()

    # Căn giữa cửa sổ
    view_window.update_idletasks()
    x = (view_window.winfo_screenwidth() // 2) - (1000 // 2)
    y = (view_window.winfo_screenheight() // 2) - (600 // 2)
    view_window.geometry(f"1000x600+{x}+{y}")

    # Tiêu đề
    tk.Label(view_window, text="📊 XEM CHI TIÊU", font=FONT_TITLE, bg="#F5F5F5", fg="#333333").pack(pady=(20, 20))

    # Frame chính
    main_frame = tk.Frame(view_window, bg="#F5F5F5")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    # Frame lọc
    frame_filter = tk.LabelFrame(main_frame, text="Lọc dữ liệu", font=FONT_SUBTITLE, bg="#FFFFFF",
                                 fg="#333333", padx=15, pady=10)
    frame_filter.pack(fill=tk.X, pady=(0, 15))

    tk.Label(frame_filter, text="Ngày:", font=FONT_NORMAL, bg="#FFFFFF").grid(row=0, column=0, padx=5)
    filter_ngay = DateEntry(frame_filter, date_pattern='yyyy-mm-dd', font=FONT_SMALL)
    filter_ngay.grid(row=0, column=1, padx=5)
    tk.Button(frame_filter, text="Lọc theo ngày",
              command=lambda: hien_thi_du_lieu(filter_ngay.get_date().strftime("%Y-%m-%d")),
              font=FONT_SMALL, bg="#B0E0E6", fg="#FFFFFF", relief=tk.FLAT).grid(row=0, column=2, padx=5)

    tk.Label(frame_filter, text="Tháng:", font=FONT_NORMAL, bg="#FFFFFF").grid(row=0, column=3, padx=5)
    filter_thang = ttk.Combobox(frame_filter, values=list(range(1, 13)), width=5, state="readonly",
                                font=FONT_SMALL)
    filter_thang.grid(row=0, column=4)
    filter_thang.set(datetime.now().month)

    tk.Label(frame_filter, text="Năm:", font=FONT_NORMAL, bg="#FFFFFF").grid(row=0, column=5, padx=5)
    filter_nam = ttk.Combobox(frame_filter, values=list(range(2020, datetime.now().year + 1)), width=7,
                              state="readonly", font=FONT_SMALL)
    filter_nam.grid(row=0, column=6)
    filter_nam.set(datetime.now().year)

    tk.Button(frame_filter, text="Lọc theo tháng",
              command=lambda: hien_thi_du_lieu(None, int(filter_thang.get()), int(filter_nam.get())),
              font=FONT_SMALL, bg="#DDA0DD", fg="#FFFFFF", relief=tk.FLAT).grid(row=0, column=7, padx=5)
    tk.Button(frame_filter, text="Lọc theo năm",
              command=lambda: hien_thi_du_lieu(None, None, int(filter_nam.get())),
              font=FONT_SMALL, bg="#F0E68C", fg="#333333", relief=tk.FLAT).grid(row=0, column=8, padx=5)
    tk.Button(frame_filter, text="Hiển thị tất cả", command=hien_thi_du_lieu,
              font=FONT_SMALL, bg="#98D8C8", fg="#FFFFFF", relief=tk.FLAT).grid(row=0, column=9, padx=5)

    # Bảng hiển thị
    frame_table = tk.Frame(main_frame, bg="#FFFFFF")
    frame_table.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

    tree = ttk.Treeview(frame_table, columns=("ID", "Ngày", "Danh mục", "Số tiền", "Ghi chú"), show="headings")
    tree.heading("ID", text="ID")
    tree.heading("Ngày", text="Ngày")
    tree.heading("Danh mục", text="Danh mục")
    tree.heading("Số tiền", text="Số tiền")
    tree.heading("Ghi chú", text="Ghi chú")
    tree.column("ID", width=50, anchor="center")
    tree.column("Ngày", width=120, anchor="center")
    tree.column("Danh mục", width=120)
    tree.column("Số tiền", width=150, anchor="e")
    tree.column("Ghi chú", width=300)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    scrollbar = ttk.Scrollbar(frame_table, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # Nút chức năng
    btn_frame = tk.Frame(main_frame, bg="#F5F5F5")
    btn_frame.pack(fill=tk.X)

    # Frame chứa 2 nút
    button_container = tk.Frame(btn_frame, bg="#F5F5F5")
    button_container.pack(pady=10)

    # Nút sửa
    btn_edit = tk.Button(button_container, text="✏️ Sửa chi tiêu đã chọn", command=sua_chi_tieu,
                         font=FONT_SUBTITLE, bg="#4FC3A1", fg="#FFFFFF", relief=tk.FLAT, padx=20, pady=10)
    btn_edit.pack(side=tk.LEFT, padx=10)

    # Nút xóa
    btn_delete = tk.Button(button_container, text="🗑️ Xóa chi tiêu đã chọn", command=xoa_chi_tieu,
                           font=FONT_SUBTITLE, bg="#FFB6C1", fg="#FFFFFF", relief=tk.FLAT, padx=20, pady=10)
    btn_delete.pack(side=tk.LEFT, padx=10)

    # Hiển thị dữ liệu ban đầu
    hien_thi_du_lieu()

def show_chart_window():
    """Hiển thị cửa sổ biểu đồ riêng biệt"""
    chart_window = tk.Toplevel(root)
    chart_window.title("Biểu đồ chi tiêu")
    chart_window.geometry("500x400")
    chart_window.configure(bg="#F5F5F5")
    chart_window.transient(root)
    chart_window.grab_set()

    # Căn giữa cửa sổ
    chart_window.update_idletasks()
    x = (chart_window.winfo_screenwidth() // 2) - (500 // 2)
    y = (chart_window.winfo_screenheight() // 2) - (400 // 2)
    chart_window.geometry(f"500x400+{x}+{y}")

    # Tiêu đề
    tk.Label(chart_window, text="📈 BIỂU ĐỒ CHI TIÊU", font=FONT_TITLE, bg="#F5F5F5", fg="#333333").pack(pady=(30, 30))

    # Frame chính
    main_frame = tk.Frame(chart_window, bg="#F5F5F5")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=20)

    btn_frame = tk.Frame(main_frame, bg="#F5F5F5")
    btn_frame.pack()

    btn1 = create_rounded_button(btn_frame, "📊 Biểu đồ tròn", ve_bieu_do_tron, "#FFB6C1", "#FFFFFF", 25, 2)
    btn1.pack(pady=10, fill=tk.X)

    btn2 = create_rounded_button(btn_frame, "📈 Biểu đồ xu hướng", ve_bieu_do_xu_huong, "#DDA0DD", "#FFFFFF", 25, 2)
    btn2.pack(pady=10, fill=tk.X)
def get_total_expenses():
    """Lấy tổng chi tiêu của user hiện tại"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(So_tien) FROM ChiTieu WHERE UserID = %s", (current_user_id,))
        result = cursor.fetchone()
        conn.close()
        return float(result[0] or 0)
    except:
        return 0

def get_expense_count():
    """Lấy số lượng chi tiêu"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM ChiTieu WHERE UserID = %s", (current_user_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0
    except:
        return 0

def get_monthly_expense():
    """Lấy chi tiêu tháng hiện tại"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        current_month = datetime.now().month
        current_year = datetime.now().year
        cursor.execute("SELECT SUM(So_tien) FROM ChiTieu WHERE UserID = %s AND MONTH(Ngay) = %s AND YEAR(Ngay) = %s",
                       (current_user_id, current_month, current_year))
        result = cursor.fetchone()
        conn.close()
        return float(result[0] or 0)
    except:
        return 0

def chatbot_tu_van():
    chatbot_window = tk.Toplevel(root)
    chatbot_window.title("Financial Advisor - Trợ lý tài chính")
    chatbot_window.geometry("600x700")
    chatbot_window.configure(bg="#F0F8FF")
    chatbot_window.transient(root)
    chatbot_window.grab_set()

    # Căn giữa cửa sổ
    chatbot_window.update_idletasks()
    x = (chatbot_window.winfo_screenwidth() // 2) - (600 // 2)
    y = (chatbot_window.winfo_screenheight() // 2) - (700 // 2)
    chatbot_window.geometry(f"600x700+{x}+{y}")

    # Header
    header_frame = tk.Frame(chatbot_window, bg="#4FC3A1", height=80)
    header_frame.pack(fill=tk.X)
    header_frame.pack_propagate(False)

    tk.Label(header_frame, text="🤖 TRỢ LÝ TÀI CHÍNH",
             font=("Segoe UI", 16, "bold"), bg="#4FC3A1", fg="white").pack(pady=20)

    # Hiển thị tin nhắn
    chat_frame = tk.Frame(chatbot_window, bg="#F0F8FF")
    chat_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    # Canvas với scrollbar cho chat
    canvas = tk.Canvas(chat_frame, bg="#F0F8FF", highlightthickness=0)
    scrollbar = ttk.Scrollbar(chat_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#F0F8FF")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    # Khung nhập tin nhắn
    input_frame = tk.Frame(chatbot_window, bg="#F0F8FF", height=80)
    input_frame.pack(fill=tk.X, padx=20, pady=10)
    input_frame.pack_propagate(False)

    # ĐỊNH NGHĨA BIẾN TRƯỚC KHI SỬ DỤNG
    chat_container = scrollable_frame
    entry_msg = tk.Entry(input_frame, font=FONT_NORMAL, relief=tk.FLAT, bd=2)

    def add_message(sender, message, is_user=False):
        """Thêm tin nhắn vào khung chat"""
        message_frame = tk.Frame(chat_container, bg="#F0F8FF")
        message_frame.pack(fill=tk.X, pady=5)

        if is_user:
            # Tin nhắn người dùng
            msg_label = tk.Label(message_frame, text=message,
                                 font=FONT_NORMAL, bg="#DCF8C6",
                                 fg="#333333", justify=tk.LEFT,
                                 wraplength=400, padx=15, pady=10)
            msg_label.pack(side=tk.RIGHT, padx=10)
            tk.Label(message_frame, text="👤", bg="#F0F8FF",
                     font=("Arial", 12)).pack(side=tk.RIGHT)
        else:
            # Tin nhắn bot (bên trái)
            tk.Label(message_frame, text="🤖", bg="#F0F8FF",
                     font=("Arial", 12)).pack(side=tk.LEFT)
            msg_label = tk.Label(message_frame, text=message,
                                 font=FONT_NORMAL, bg="#FFFFFF",
                                 fg="#333333", justify=tk.LEFT,
                                 wraplength=400, padx=15, pady=10)
            msg_label.pack(side=tk.LEFT, padx=10)

        # Cuộn xuống dưới cùng
        canvas.update_idletasks()
        canvas.yview_moveto(1.0)

    def send_message():
        """Xử lý tin nhắn người dùng gửi"""
        message = entry_msg.get().strip()
        if not message:
            return

        # Hiển thị tin nhắn người dùng
        add_message("user", message, is_user=True)
        entry_msg.delete(0, tk.END)

        # Xử lý và trả lời
        response = process_with_ai(message)
        add_message("bot", response, is_user=False)

    def quick_response(question):
        """Xử lý câu hỏi nhanh từ nút"""
        add_message("user", question, is_user=True)
        response = process_with_ai(question)
        add_message("bot", response, is_user=False)

    # ========== MACHINE LEARNING ==========

    def get_user_spending_data():
        """Lấy dữ liệu chi tiêu của user để phân tích"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            query = """
                SELECT Ngay, Danh_muc, So_tien, Ghi_chu 
                FROM ChiTieu 
                WHERE UserID = %s 
                ORDER BY Ngay
            """
            cursor.execute(query, (current_user_id,))
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                return None

            # Chuyển đổi thành DataFrame thủ công
            df = pd.DataFrame(rows, columns=['Ngay', 'Danh_muc', 'So_tien', 'Ghi_chu'])

            # Chuyển đổi kiểu dữ liệu
            df['Ngay'] = pd.to_datetime(df['Ngay'])
            df['So_tien'] = pd.to_numeric(df['So_tien'])
            df['Thang'] = df['Ngay'].dt.to_period('M')
            df['Ngay_trong_tuan'] = df['Ngay'].dt.dayofweek
            df['Ngay_trong_thang'] = df['Ngay'].dt.day

            return df
        except Exception as e:
            return None

    def predict_future_spending():
        """Dự đoán chi tiêu trong tương lai bằng Linear Regression"""
        df = get_user_spending_data()
        if df is None or len(df) < 10:
            return "🤔 Cần thêm dữ liệu chi tiêu (ít nhất 10 giao dịch) để dự đoán tương lai!"

        try:
            # Chuẩn bị dữ liệu cho mô hình
            monthly_data = df.groupby('Thang')['So_tien'].sum().reset_index()
            monthly_data['Thang_so'] = range(len(monthly_data))

            X = monthly_data[['Thang_so']]
            y = monthly_data['So_tien']

            # Huấn luyện mô hình Linear Regression
            model = LinearRegression()
            model.fit(X, y)

            # Dự đoán 3 tháng tiếp theo
            future_months = [[len(monthly_data)], [len(monthly_data) + 1], [len(monthly_data) + 2]]
            predictions = model.predict(future_months)

            response = "🔮 DỰ ĐOÁN CHI TIÊU 3 THÁNG TỚI:\n\n"
            months = ["Tháng sau", "2 tháng tới", "3 tháng tới"]

            for i, (month, pred) in enumerate(zip(months, predictions)):
                trend = "↗️ Tăng" if pred > y.mean() else "↘️ Giảm"
                response += f"• {month}: {format_currency(pred)} ({trend})\n"

            # Phân tích xu hướng
            trend_slope = model.coef_[0]
            if trend_slope > 0:
                trend_analysis = f"📈 Xu hướng tăng: +{format_currency(trend_slope)}/tháng"
            else:
                trend_analysis = f"📉 Xu hướng giảm: {format_currency(trend_slope)}/tháng"

            response += f"\n{trend_analysis}"
            return response

        except Exception as e:
            return f"❌ Lỗi dự đoán: {str(e)}"

    def analyze_spending_patterns():
        """Phân tích mẫu chi tiêu cơ bản (fallback khi không đủ dữ liệu cho AI)"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Lấy tổng chi theo danh mục
            cursor.execute("""
                SELECT Danh_muc, SUM(So_tien) as Tong, COUNT(*) as So_luong
                FROM ChiTieu 
                WHERE UserID = %s 
                GROUP BY Danh_muc 
                ORDER BY Tong DESC
            """, (current_user_id,))

            categories = cursor.fetchall()
            conn.close()

            if not categories:
                return "🤔 Bạn chưa có chi tiêu nào để phân tích. Hãy bắt đầu thêm chi tiêu!"

            total_all = sum(float(row[1]) for row in categories)
            response = "📊 PHÂN TÍCH CHI TIÊU CỦA BẠN:\n\n"

            for category, total, count in categories:
                percentage = (float(total) / total_all) * 100
                response += f"• {category}: {format_currency(total)} ({percentage:.1f}%)\n"
                response += f"  └ {count} giao dịch\n"

            # Tìm danh mục chi nhiều nhất
            top_category = categories[0]
            response += f"\n💡 NHẬN XÉT: Bạn chi nhiều nhất cho {top_category[0]} ({format_currency(top_category[1])})"

            return response

        except Exception as e:
            return f"❌ Lỗi khi phân tích: {str(e)}"

    def analyze_spending_patterns_ml():
        """Phân tích mẫu chi tiêu bằng K-Means Clustering"""
        df = get_user_spending_data()
        if df is None or len(df) < 15:
            return analyze_spending_patterns()  # Fallback về phương pháp cũ

        try:
            # Chuẩn bị dữ liệu cho clustering
            features = df[['So_tien', 'Ngay_trong_tuan', 'Ngay_trong_thang']]
            scaler = StandardScaler()
            features_scaled = scaler.fit_transform(features)

            # Phân cụm với K-Means
            kmeans = KMeans(n_clusters=min(3, len(df) // 5), random_state=42)
            df['Cluster'] = kmeans.fit_predict(features_scaled)

            # Phân tích các cụm
            response = "🎯 PHÂN TÍCH MẪU CHI TIÊU:\n\n"

            for cluster_idx in df['Cluster'].unique():
                cluster_data = df[df['Cluster'] == cluster_idx]
                avg_amount = cluster_data['So_tien'].mean()
                common_category = cluster_data['Danh_muc'].mode()[0] if not cluster_data[
                    'Danh_muc'].mode().empty else "Đa dạng"
                common_day = cluster_data['Ngay_trong_tuan'].mode()[0]

                day_names = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]

                response += f"Nhóm {cluster_idx + 1}:**\n"
                response += f"• Số tiền TB: {format_currency(avg_amount)}\n"
                response += f"• Danh mục chính: {common_category}\n"
                response += f"• Ngày hay chi: {day_names[common_day]}\n"
                response += f"• Số giao dịch: {len(cluster_data)}\n\n"

            # Tìm insight đặc biệt
            if len(df['Cluster'].unique()) > 1:
                largest_cluster = df['Cluster'].value_counts().index[0]
                largest_data = df[df['Cluster'] == largest_cluster]
                insight_category = largest_data['Danh_muc'].mode()[0]
                insight_amount = largest_data['So_tien'].mean()

                response += f"💡 INSIGHT: Bạn thường chi {format_currency(insight_amount)} cho {insight_category}"

            return response

        except Exception as e:
            return f"❌ Lỗi phân tích AI: {str(e)}"

    def detect_spending_anomalies_ml():
        """Phát hiện bất thường bằng phương pháp thống kê"""
        df = get_user_spending_data()
        if df is None:
            return "Không có dữ liệu để phân tích!"

        try:
            # Tính Z-score để phát hiện outliers
            mean_amount = df['So_tien'].mean()
            std_amount = df['So_tien'].std()

            if std_amount == 0:  # Tránh chia cho 0
                return "✅ Không có chi tiêu bất thường nào được phát hiện!"

            df['Z_score'] = (df['So_tien'] - mean_amount) / std_amount
            anomalies = df[df['Z_score'].abs() > 2]  # Z-score > 2 là bất thường

            if anomalies.empty:
                return "✅ Không có chi tiêu bất thường nào được phát hiện!"

            response = "🚨 CHI TIÊU BẤT THƯỜNG:\n\n"

            for _, anomaly in anomalies.head(3).iterrows():
                z_score = anomaly['Z_score']
                deviation = "cao" if z_score > 0 else "thấp"
                response += f"• {anomaly['Ngay'].strftime('%d/%m/%Y')}: {format_currency(anomaly['So_tien'])} cho {anomaly['Danh_muc']}\n"
                response += f"  ⚠️ Mức độ: {'Rất cao' if z_score > 3 else 'Cao'} (Z-score: {z_score:.1f})\n\n"

            return response

        except Exception as e:
            return f"❌ Lỗi phát hiện bất thường: {str(e)}"

    def optimize_budget_recommendation():
        """Đề xuất ngân sách tối ưu dựa trên lịch sử"""
        df = get_user_spending_data()
        if df is None or len(df) < 8:
            return "💡 Hãy thêm nhiều chi tiêu hơn để nhận đề xuất ngân sách tối ưu!"

        try:
            # Phân tích chi tiêu theo danh mục
            category_stats = df.groupby('Danh_muc')['So_tien'].agg(['mean', 'count', 'std']).reset_index()
            total_mean = df['So_tien'].mean()

            response = "💰 ĐỀ XUẤT NGÂN SÁCH TỐI ƯU:\n\n"

            for _, category in category_stats.iterrows():
                current_avg = category['mean']
                optimal = current_avg * 0.9  # Giảm 10% so với trung bình

                if category['count'] > 3:  # Chỉ đề xuất cho danh mục có đủ dữ liệu
                    savings = current_avg - optimal
                    response += f"• {category['Danh_muc']}: {format_currency(optimal)} (tiết kiệm {format_currency(savings)})\n"

            monthly_saving = (category_stats['mean'].sum() * 0.1)  # Tổng tiết kiệm 10%
            response += f"\n🎯 Tổng tiết kiệm hàng tháng: {format_currency(monthly_saving)}"

            return response

        except Exception as e:
            return f"❌ Lỗi đề xuất ngân sách: {str(e)}"

    def process_with_ai(message):
        """Xử lý tin nhắn với AI thực sự"""
        message_lower = message.lower()

        # Mapping các câu hỏi với chức năng AI
        ai_functions = {
            'dự đoán': predict_future_spending,
            'tương lai': predict_future_spending,
            'dự báo': predict_future_spending,
            'phân tích': analyze_spending_patterns_ml,
            'mẫu': analyze_spending_patterns_ml,
            'bất thường': detect_spending_anomalies_ml,
            'outlier': detect_spending_anomalies_ml,
            'ngân sách': optimize_budget_recommendation,
            'tối ưu': optimize_budget_recommendation,
            'tiết kiệm': optimize_budget_recommendation
        }

        # Tìm chức năng AI phù hợp
        for keyword, ai_function in ai_functions.items():
            if keyword in message_lower:
                return ai_function()

        # Fallback cho các câu hỏi thông thường
        if any(word in message_lower for word in ["xin chào", "hello", "hi", "chào"]):
            return get_greeting_response()
        elif "cảm ơn" in message_lower:
            return "🤖 Không có gì! Tôi luôn sẵn sàng hỗ trợ bạn. Còn gì khác tôi có thể giúp không?"
        else:
            return get_ai_default_response()

    def get_greeting_response():
        """Phản hồi chào hỏi thông minh"""
        df = get_user_spending_data()
        if df is not None and len(df) > 0:
            recent_spending = df['So_tien'].tail(5).mean()
            total_spent = df['So_tien'].sum()

            greetings = [
                f"Xin chào {current_username}! 🤖 Tôi đã phân tích {len(df)} giao dịch của bạn. Chi tiêu gần đây: {format_currency(recent_spending)}",
                f"Chào bạn! 📊 Tổng chi tiêu của bạn: {format_currency(total_spent)}. Tôi có thể giúp gì thêm?",
                f"Hello {current_username}! 💰 Tôi thấy bạn có {len(df)} giao dịch. Sẵn sàng phân tích chi tiêu!"
            ]
        else:
            greetings = [
                f"Xin chào {current_username}! 🤖 Tôi là trợ lý AI tài chính. Hãy bắt đầu thêm chi tiêu!",
                f"Chào bạn! 📊 Hãy thêm chi tiêu đầu tiên để tôi có thể phân tích!",
                f"Hello {current_username}! 💰 Sẵn sàng giúp bạn quản lý tài chính!"
            ]

        import random
        return random.choice(greetings)

    def get_ai_default_response():
        """Phản hồi mặc định thông minh"""
        df = get_user_spending_data()

        if df is not None and len(df) > 10:
            suggestions = [
                "Tôi có thể dự đoán chi tiêu tương lai của bạn dựa trên dữ liệu hiện có!",
                "Muốn tôi phân tích các mẫu chi tiêu ẩn trong dữ liệu của bạn?",
                "Tôi có thể phát hiện chi tiêu bất thường mà bạn có thể chưa nhận ra!",
                "Để tôi đề xuất ngân sách tối ưu dựa trên thói quen chi tiêu của bạn!"
            ]
        else:
            suggestions = [
                "Hãy thêm nhiều chi tiêu hơn để tôi có thể phân tích sâu hơn!",
                "Với nhiều dữ liệu hơn, tôi có thể dự đoán xu hướng chi tiêu của bạn!",
                "Thêm 10-15 giao dịch để tôi phân tích mẫu chi tiêu bằng AI!"
            ]

        import random
        default = random.choice(suggestions)
        return f"🤖 {default}\n\nHãy thử một trong các nút bên dưới để trải nghiệm AI!"

    # ========== GIAO DIỆN NGƯỜI DÙNG ==========

    # BÂY GIỜ MỚI ĐẶT CÁC WIDGET VÀ BIND EVENTS
    entry_msg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
    entry_msg.bind("<Return>", lambda e: send_message())

    btn_send = tk.Button(input_frame, text="Gửi", command=send_message,
                         bg="#4FC3A1", fg="white", font=FONT_SUBTITLE, relief=tk.FLAT)
    btn_send.pack(side=tk.RIGHT)

    # Các nút AI thực sự
    quick_buttons_frame = tk.Frame(chatbot_window, bg="#F0F8FF")
    quick_buttons_frame.pack(fill=tk.X, padx=20, pady=10)

    quick_questions = [
        ("🔮 Dự đoán tương lai", "dự đoán chi tiêu"),
        ("🎯 Phân tích mẫu", "phân tích mẫu chi tiêu"),
        ("🚨 Bất thường", "phát hiện bất thường"),
        ("💰 Ngân sách tối ưu", "đề xuất ngân sách")
    ]

    for i, (btn_text, question) in enumerate(quick_questions):
        btn = tk.Button(quick_buttons_frame, text=btn_text,
                        command=lambda q=question: quick_response(q),
                        bg="#6A5ACD", fg="white", font=FONT_SMALL,
                        relief=tk.FLAT, padx=10, pady=8, width=15)
        btn.grid(row=0, column=i, padx=5, sticky="ew")
        quick_buttons_frame.columnconfigure(i, weight=1)

    # Pack canvas và scrollbar
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Tin nhắn chào mừng với AI
    welcome_msg = """🤖 TRỢ LÝ TÀI CHÍNH 

Tôi sử dụng Machine Learning để:
• 🔮 Dự đoán chi tiêu tương lai
• 🎯 Phân tích mẫu chi tiêu ẩn  
• 🚨 Phát hiện bất thường tự động
• 💰 Đề xuất ngân sách tối ưu

Hãy thử các tính năng bằng cách nhập câu hỏi hoặc sử dụng nút bên dưới!"""

    add_message("bot", welcome_msg, is_user=False)
    entry_msg.focus()

    return chatbot_window


def ai_canh_bao_bat_thuong():
    """Phát hiện chi tiêu bất thường so với thói quen"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Lấy chi tiêu 6 tháng gần nhất theo danh mục
        cursor.execute("""
            SELECT YEAR(Ngay) as nam, MONTH(Ngay) as thang, 
                   Danh_muc, SUM(So_tien) as tong_thang
            FROM ChiTieu 
            WHERE UserID = %s 
            GROUP BY YEAR(Ngay), MONTH(Ngay), Danh_muc
            ORDER BY nam DESC, thang DESC
            LIMIT 30  # Lấy nhiều hơn để phân tích
        """, (current_user_id,))

        all_data = cursor.fetchall()
        conn.close()

        if len(all_data) < 3:
            return "📊 Cần thêm dữ liệu chi tiêu để phân tích cảnh báo!"

        # Nhóm dữ liệu theo danh mục
        from collections import defaultdict
        category_data = defaultdict(list)

        for nam, thang, danh_muc, tong_thang in all_data:
            category_data[danh_muc].append((nam, thang, float(tong_thang)))

        # Phân tích bất thường cho từng danh mục
        warnings = []

        for category, data in category_data.items():
            if len(data) < 2:  # Cần ít nhất 2 tháng để so sánh
                continue

            current_month = data[0]  # Tháng gần nhất
            previous_months = data[1:]  # Các tháng trước

            # Tính trung bình các tháng trước
            amounts = [amount for _, _, amount in previous_months]
            if not amounts:
                continue

            avg_previous = sum(amounts) / len(amounts)
            current_amount = current_month[2]

            # Ngưỡng cảnh báo: tăng 100% so với trung bình
            if current_amount > avg_previous * 2.0 and current_amount > 500000:  # Trên 500k và tăng 100%
                increase_pct = ((current_amount - avg_previous) / avg_previous) * 100
                warnings.append({
                    'category': category,
                    'current': current_amount,
                    'average': avg_previous,
                    'increase': increase_pct,
                    'month': f"{current_month[1]:02d}/{current_month[0]}"
                })

        # Tạo cửa sổ cảnh báo
        warning_window = tk.Toplevel(root)
        warning_window.title("🚨 Cảnh Báo Chi Tiêu Bất Thường")
        warning_window.geometry("700x500")
        warning_window.configure(bg="#FFF0F0")
        warning_window.transient(root)
        warning_window.grab_set()

        # Căn giữa
        warning_window.update_idletasks()
        x = (warning_window.winfo_screenwidth() // 2) - (700 // 2)
        y = (warning_window.winfo_screenheight() // 2) - (500 // 2)
        warning_window.geometry(f"700x500+{x}+{y}")

        # Header
        header_frame = tk.Frame(warning_window, bg="#FF6B6B", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="🚨 CẢNH BÁO CHI TIÊU BẤT THƯỜNG",
                 font=("Segoe UI", 18, "bold"), bg="#FF6B6B", fg="white").pack(pady=20)

        # Nội dung cảnh báo
        content_frame = tk.Frame(warning_window, bg="#FFF0F0", padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)

        if warnings:
            # Sắp xếp theo mức độ tăng
            warnings.sort(key=lambda x: x['increase'], reverse=True)

            for i, warning in enumerate(warnings):
                warning_frame = tk.Frame(content_frame, bg="#FFE0E0", relief=tk.RAISED, bd=1, pady=10)
                warning_frame.pack(fill=tk.X, pady=5)

                # Icon cảnh báo
                tk.Label(warning_frame, text="⚠️", font=("Arial", 16),
                         bg="#FFE0E0").pack(side=tk.LEFT, padx=10)

                # Thông tin cảnh báo
                info_frame = tk.Frame(warning_frame, bg="#FFE0E0")
                info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

                tk.Label(info_frame,
                         text=f"Chi tiêu {warning['category']} tháng {warning['month']}",
                         font=("Segoe UI", 12, "bold"), bg="#FFE0E0", fg="#D63031").pack(anchor="w")

                tk.Label(info_frame,
                         text=f"Tăng {warning['increase']:.0f}% so với trung bình",
                         font=("Segoe UI", 10), bg="#FFE0E0", fg="#E17055").pack(anchor="w")

                tk.Label(info_frame,
                         text=f"Hiện tại: {format_currency(warning['current'])} | Trung bình: {format_currency(warning['average'])}",
                         font=("Segoe UI", 9), bg="#FFE0E0", fg="#666666").pack(anchor="w")

            # Lời khuyên
            advice_frame = tk.Frame(content_frame, bg="#FFF0F0", pady=20)
            advice_frame.pack(fill=tk.X)

            advice_text = """💡 LỜI KHUYÊN:
• Kiểm tra lại chi tiêu cho các danh mục trên
• Xem xét cắt giảm nếu không thực sự cần thiết  
• Thiết lập ngân sách cho từng danh mục"""

            tk.Label(advice_frame, text=advice_text, font=FONT_NORMAL,
                     bg="#FFF0F0", fg="#2D3436", justify=tk.LEFT).pack(anchor="w")

        else:
            # Không có cảnh báo
            success_frame = tk.Frame(content_frame, bg="#E8F5E8", relief=tk.RAISED, bd=1, pady=30)
            success_frame.pack(fill=tk.BOTH, expand=True)

            tk.Label(success_frame, text="✅", font=("Arial", 48),
                     bg="#E8F5E8", fg="#27AE60").pack(pady=10)
            tk.Label(success_frame, text="KHÔNG CÓ CẢNH BÁO NÀO",
                     font=("Segoe UI", 16, "bold"), bg="#E8F5E8", fg="#27AE60").pack()
            tk.Label(success_frame, text="Chi tiêu của bạn đang trong tầm kiểm soát!",
                     font=FONT_NORMAL, bg="#E8F5E8", fg="#666666").pack(pady=10)

        # Nút đóng
        btn_close = tk.Button(warning_window, text="Đóng",
                              command=warning_window.destroy,
                              bg="#4FC3A1", fg="white", font=FONT_SUBTITLE,
                              relief=tk.FLAT, padx=30, pady=10)
        btn_close.pack(pady=20)

    except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể phân tích cảnh báo: {str(e)}")


def show_home_page():
    """Hiển thị trang chủ với 3 nút chức năng chính"""
    # Kiểm tra nếu là admin thì hiển thị giao diện quản lý users
    if current_username == "admin":
        show_admin_panel()
        return

    # Xóa tất cả widget cũ
    for widget in root.winfo_children():
        widget.destroy()

    root.title("Trang chủ - Quản lý chi tiêu cá nhân")
    root.geometry("1000x750")
    root.resizable(True, True)  # SỬA TỪ KHÔNG CÓ THÀNH CÓ
    root.configure(bg="#F5F5F5")

    # Header với avatar và thông tin
    header_frame = tk.Frame(root, bg="#FFFFFF", height=150)
    header_frame.pack(fill=tk.X, padx=0, pady=0)
    header_frame.pack_propagate(False)

    # Avatar
    avatar_frame = tk.Frame(header_frame, bg="#FFFFFF")
    avatar_frame.pack(side=tk.LEFT, padx=30, pady=20)

    avatar_canvas = tk.Canvas(avatar_frame, width=100, height=100, bg="#FFFFFF", highlightthickness=0)
    avatar_canvas.pack()
    avatar_canvas.create_oval(5, 5, 95, 95, fill="#98D8C8", outline="#98D8C8", width=2)
    avatar_canvas.create_text(50, 50, text=current_username[0].upper(), font=("Segoe UI", 40, "bold"), fill="#FFFFFF")

    # Thông tin tài khoản
    info_frame = tk.Frame(header_frame, bg="#FFFFFF")
    info_frame.pack(side=tk.LEFT, padx=20, pady=20, anchor="w")

    tk.Label(info_frame, text=f"Xin chào, {current_username}!", font=FONT_TITLE, bg="#FFFFFF", fg="#333333").pack(
        anchor="w")
    tk.Label(info_frame, text=f"Tài khoản: {current_username}", font=FONT_NORMAL, bg="#FFFFFF", fg="#666666").pack(
        anchor="w", pady=(5, 0))

    # Nút đăng xuất
    logout_btn = tk.Button(header_frame, text="Đăng xuất", command=logout, bg="#FFB6C1", fg="#FFFFFF",
                           font=FONT_SMALL, relief=tk.FLAT, cursor="hand2", padx=15, pady=5)
    logout_btn.pack(side=tk.RIGHT, padx=30, pady=20)

    # Thống kê tổng quan
    stats_frame = tk.Frame(root, bg="#F5F5F5", padx=20, pady=20)
    stats_frame.pack(fill=tk.X)

    total_expenses = get_total_expenses()
    expense_count = get_expense_count()
    monthly_expense = get_monthly_expense()

    # Tạo 3 card thống kê trong grid
    cards_container = tk.Frame(stats_frame, bg="#F5F5F5")
    cards_container.pack(fill=tk.X)

    stats_data = [
        ("Tổng chi tiêu", f"{format_currency(total_expenses)} VNĐ", "#4FC3A1"),
        ("Số lượng chi tiêu", f"{expense_count} giao dịch", "#DDA0DD"),
        ("Chi tiêu tháng này", f"{format_currency(monthly_expense)} VNĐ", "#FFB6C1")
    ]

    for i, (title, value, color) in enumerate(stats_data):
        card = tk.Frame(cards_container, bg=color, relief=tk.RAISED, bd=2, padx=20, pady=15)
        card.grid(row=0, column=i, padx=5, sticky="nsew")
        cards_container.columnconfigure(i, weight=1)

        tk.Label(card, text=title, font=FONT_SMALL, bg=color, fg="white").pack()
        tk.Label(card, text=value, font=("Segoe UI", 14, "bold"),
                 bg=color, fg="white").pack(pady=(5, 0))

    # ====== 3 NÚT CHỨC NĂNG CHÍNH ======
    buttons_frame = tk.Frame(root, bg="#F5F5F5")
    buttons_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=30)

    def create_feature_button(parent, text, command, color):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            font=("Segoe UI", 16, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=15,
            pady=12,
            width=20
        )
        return btn

    # Nút 1: Thêm chi tiêu
    btn_add = create_feature_button(buttons_frame, "➕ THÊM CHI TIÊU",
                                    show_add_expense_window, "#4FC3A1")
    btn_add.pack(pady=10, fill=tk.X)

    # Nút 2: Xem chi tiêu
    btn_view = create_feature_button(buttons_frame, "📊 XEM CHI TIÊU",
                                     show_view_expense_window, "#DDA0DD")
    btn_view.pack(pady=10, fill=tk.X)

    # Nút 3: Biểu đồ
    btn_chart = create_feature_button(buttons_frame, "📈 BIỂU ĐỒ",
                                      show_chart_window, "#FFB6C1")
    btn_chart.pack(pady=10, fill=tk.X)

    # 2 NÚT
    ai_frame = tk.Frame(buttons_frame, bg="#F5F5F5")
    ai_frame.pack(fill=tk.X, pady=10)

    btn_chatbot = create_feature_button(ai_frame, "🤖 TRỢ LÝ TÀI CHÍNH", chatbot_tu_van, "#6A5ACD")
    btn_chatbot.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

    btn_warning = create_feature_button(ai_frame, "🚨 CẢNH BÁO", ai_canh_bao_bat_thuong, "#FF6B6B")
    btn_warning.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=5)

def logout():
    """Đăng xuất"""
    global current_user_id, current_username, selected_category
    if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn đăng xuất?"):
        current_user_id = None
        current_username = None
        selected_category = None
        show_login()

# ======== CHỨC NĂNG QUẢN LÝ USER ========
def hien_thi_users():
    """Hiển thị danh sách users"""
    global tree_users
    for row in tree_users.get_children():
        tree_users.delete(row)
    try:
        users = get_all_users()
        for user_id, username, password in users:
            tree_users.insert("", tk.END, values=(user_id, username, password))
    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Có lỗi khi đọc dữ liệu:\n{e}")

def xoa_user():
    """Xóa user"""
    global tree_users
    selected = tree_users.selection()
    if not selected:
        messagebox.showwarning("Chưa chọn", "Vui lòng chọn một user để xóa.")
        return

    item = tree_users.item(selected[0])
    user_id = item['values'][0]
    username = item['values'][1]

    if username == "admin":
        messagebox.showwarning("Không thể xóa", "Không thể xóa tài khoản admin!")
        return

    if not messagebox.askyesno("Xác nhận",
                               f"Bạn có chắc muốn xóa user '{username}' (ID: {user_id})?\nTất cả chi tiêu của user này cũng sẽ bị xóa!"):
        return

    if delete_user(user_id):
        messagebox.showinfo("Thành công", f"Đã xóa user '{username}'!")
        hien_thi_users()
    else:
        messagebox.showerror("Lỗi", "Không thể xóa user này!")

def show_admin_panel():
    for widget in root.winfo_children():
        widget.destroy()

    root.title("Quản lý tài khoản người dùng - Admin")
    root.geometry("700x500")
    root.resizable(True, True)

    title_frame = tk.Frame(root)
    title_frame.pack(pady=10)
    tk.Label(title_frame, text="QUẢN LÝ TÀI KHOẢN NGƯỜI DÙNG", font=("Arial", 16, "bold")).pack()
    tk.Label(title_frame, text="(Chế độ Admin)", font=("Arial", 10), fg="gray").pack()

    # Bảng hiển thị users
    global tree_users
    frame_table = tk.Frame(root)
    frame_table.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

    tree_users = ttk.Treeview(frame_table, columns=("ID", "Username", "Password"), show="headings")
    tree_users.heading("ID", text="ID")
    tree_users.heading("Username", text="Tên đăng nhập")
    tree_users.heading("Password", text="Mật khẩu")
    tree_users.column("ID", width=80, anchor="center")
    tree_users.column("Username", width=200, anchor="center")
    tree_users.column("Password", width=200, anchor="center")
    tree_users.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # Scrollbar
    scrollbar_users = ttk.Scrollbar(frame_table, orient=tk.VERTICAL, command=tree_users.yview)
    tree_users.configure(yscrollcommand=scrollbar_users.set)
    scrollbar_users.pack(side=tk.RIGHT, fill=tk.Y)

    # Nút chức năng
    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Làm mới", command=hien_thi_users, width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Xóa user", command=xoa_user, width=15, fg="red").pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Đăng xuất", command=logout, width=15, fg="blue").pack(side=tk.LEFT, padx=5)
    hien_thi_users()

# ======== KHỞI TẠO ỨNG DỤNG ========
root = tk.Tk()
root.title("Quản lý chi tiêu cá nhân - Đăng nhập")
root.geometry("400x250")
root.resizable(True, True)

# Khởi tạo database
try:
    init_database()
except Exception as e:
    messagebox.showerror("Lỗi", f"Không thể kết nối database:\n{e}")

show_login()
root.mainloop()