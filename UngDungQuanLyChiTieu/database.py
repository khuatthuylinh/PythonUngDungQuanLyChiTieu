import mysql.connector

def get_connection():
    """Kết nối MySQL"""
    return mysql.connector.connect(
        host="localhost",
        user="root",  # user MySQL của bạn
        password="123456",  # mật khẩu
        database="ChiTieuDB"
    )

def init_database():
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            # Bảng Users
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Users (
                    UserID INT AUTO_INCREMENT PRIMARY KEY,
                    Username VARCHAR(50) UNIQUE NOT NULL,
                    Password VARCHAR(255) NOT NULL
                )
            """)

            # Bảng ChiTieu
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ChiTieu (
                    ID INT AUTO_INCREMENT PRIMARY KEY,
                    Ngay DATE NOT NULL,
                    Danh_muc VARCHAR(50),
                    So_tien DECIMAL(15, 2),
                    Ghi_chu TEXT,
                    UserID INT,
                    FOREIGN KEY (UserID) REFERENCES Users(UserID)
                )
            """)
        conn.commit()
    except Exception as e:
        # Không in lỗi ra console
        pass
    finally:
        if 'conn' in locals():
            conn.close()


def check_login(username, password):
    """Kiểm tra đăng nhập"""
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT UserID, Password FROM Users WHERE Username = %s", (username,))
            result = cur.fetchone()
        if result and result[1] == password:
            return result[0]
        return None
    except Exception:
        return None
    finally:
        conn.close()


def register_user(username, password):
    """Đăng ký người dùng mới"""
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM Users WHERE Username = %s", (username,))
            if cur.fetchone():
                return False  # Tên đã tồn tại
            cur.execute("INSERT INTO Users (Username, Password) VALUES (%s, %s)", (username, password))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def get_username(user_id):
    """Lấy tên người dùng từ UserID"""
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT Username FROM Users WHERE UserID = %s", (user_id,))
            result = cur.fetchone()
        return result[0] if result else None
    except Exception:
        return None
    finally:
        conn.close()


def get_all_users():
    """Lấy danh sách tất cả user"""
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT UserID, Username, Password FROM Users ORDER BY UserID")
            return cur.fetchall()
    except Exception:
        return []
    finally:
        conn.close()


def delete_user(user_id):
    """Xóa người dùng (không xóa admin)"""
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT Username FROM Users WHERE UserID = %s", (user_id,))
            result = cur.fetchone()
            if result and result[0] == "admin":
                return False
            cur.execute("DELETE FROM ChiTieu WHERE UserID = %s", (user_id,))
            cur.execute("DELETE FROM Users WHERE UserID = %s", (user_id,))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()
