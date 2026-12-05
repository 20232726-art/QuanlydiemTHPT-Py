from .db_config import get_connection

def check_login(username, password):
    """
    Kiểm tra đăng nhập và trả về role nếu thành công
    Trả về None nếu thất bại
    """
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        # Truy vấn bảng Users
        sql = "SELECT Role FROM Users WHERE Username = %s AND Password = %s"
        cursor.execute(sql, (username, password))
        result = cursor.fetchone()

        if result:
            print(f"Login successful for {username}: {result[0]}")  # Debug
            return result[0]  # Role: Admin/Teacher/Student
        else:
            print(f"Login failed for {username}")  # Debug
            return None
    except Exception as e:
        print("Lỗi khi kiểm tra đăng nhập:", e)
        return None
    finally:
        conn.close()


def get_user_by_username(username):
    """Lấy thông tin user theo username."""
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = "SELECT UserID, Username, Role FROM Users WHERE Username = %s"
        cursor.execute(sql, (username,))
        row = cursor.fetchone()
        if not row:
            return None
        return {
            'UserID': row[0],
            'Username': row[1],
            'Role': row[2]
        }
    except Exception as e:
        print("Lỗi khi lấy user theo username:", e)
        return None
    finally:
        conn.close()


def _generate_user_id_from_username(username, cursor):
    base_id = username.upper().replace('HS_', 'U_')
    user_id = base_id
    suffix = 1
    while True:
        cursor.execute("SELECT UserID FROM Users WHERE UserID = %s", (user_id,))
        if not cursor.fetchone():
            break
        user_id = f"{base_id}_{suffix}"
        suffix += 1
    return user_id


def create_user(username, password, role, conn=None):
    """Tạo user mới. Nếu username đã tồn tại, trả về UserID hiện có."""
    own_conn = False
    if conn is None:
        conn = get_connection()
        own_conn = True
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Users WHERE Username = %s", (username,))
        existing = cursor.fetchone()
        if existing:
            return existing[0]

        user_id = _generate_user_id_from_username(username, cursor)
        sql = "INSERT INTO Users (UserID, Username, Password, Role) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (user_id, username, password, role))
        if own_conn:
            conn.commit()
        return user_id
    except Exception as e:
        print("Lỗi khi tạo user mới:", e)
        return None
    finally:
        if own_conn:
            conn.close()


def get_teacher_by_username(username):
    """Lấy thông tin giáo viên theo username."""
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = """
        SELECT t.TeacherID, t.FullName, t.UserID
        FROM Teachers t
        JOIN Users u ON t.UserID = u.UserID
        WHERE u.Username = %s
        """
        cursor.execute(sql, (username,))
        row = cursor.fetchone()
        if not row:
            return None
        return {
            'TeacherID': row[0],
            'FullName': row[1],
            'UserID': row[2]
        }
    except Exception as e:
        print("Lỗi khi lấy giáo viên theo username:", e)
        return None
    finally:
        conn.close()


def get_all_users():
    """Lấy danh sách tất cả users để debug"""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = "SELECT UserID, Username, Role FROM Users"
        cursor.execute(sql)
        rows = cursor.fetchall()

        users = []
        for row in rows:
            user = {
                'UserID': row[0],
                'Username': row[1],
                'Role': row[2]
            }
            users.append(user)

        return users
    except Exception as e:
        print("Lỗi khi lấy danh sách users:", e)
        return []
    finally:
        conn.close()

def get_all_teachers():
    """Lấy danh sách tất cả giáo viên"""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT t.TeacherID, t.FullName, t.Gender, t.Phone, t.Email, u.Username
        FROM Teachers t
        JOIN Users u ON t.UserID = u.UserID
        WHERE u.Role = 'Teacher'
        ORDER BY t.FullName
        """
        cursor.execute(sql)
        rows = cursor.fetchall()

        teachers = []
        for row in rows:
            teacher = {
                'TeacherID': row[0],
                'FullName': row[1],
                'Gender': row[2],
                'Phone': row[3],
                'Email': row[4],
                'Username': row[5]
            }
            teachers.append(teacher)

        return teachers
    except Exception as e:
        print("Lỗi khi lấy danh sách giáo viên:", e)
        return []
    finally:
        conn.close()


def _generate_teacher_id(cursor):
    cursor.execute("SELECT TeacherID FROM Teachers")
    rows = cursor.fetchall()
    max_index = -1
    for row in rows:
        teacher_id = row[0]
        if teacher_id and teacher_id.startswith('GV'):
            suffix = teacher_id[2:]
            try:
                value = int(suffix)
                if value > max_index:
                    max_index = value
            except ValueError:
                continue
    return f"GV{max_index + 1:03d}"


def get_teacher_by_id(teacher_id):
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = """
        SELECT t.TeacherID, t.FullName, t.Gender, t.Phone, t.Email, u.Username
        FROM Teachers t
        JOIN Users u ON t.UserID = u.UserID
        WHERE t.TeacherID = %s
        """
        cursor.execute(sql, (teacher_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return {
            'TeacherID': row[0],
            'FullName': row[1],
            'Gender': row[2],
            'Phone': row[3],
            'Email': row[4],
            'Username': row[5]
        }
    except Exception as e:
        print("Lỗi khi lấy giáo viên theo ID:", e)
        return None
    finally:
        conn.close()


def create_teacher(data):
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Users WHERE Username = %s", (data['Username'],))
        existing = cursor.fetchone()
        if existing:
            print(f"Username đã tồn tại: {data['Username']}")
            return None

        user_id = create_user(data['Username'], data['Password'], 'Teacher', conn)
        if not user_id:
            return None

        teacher_id = _generate_teacher_id(cursor)
        sql = "INSERT INTO Teachers (TeacherID, FullName, Gender, Phone, Email, UserID) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(sql, (
            teacher_id,
            data['FullName'],
            data['Gender'],
            data['Phone'],
            data['Email'],
            user_id
        ))
        conn.commit()
        return teacher_id
    except Exception as e:
        print("Lỗi khi tạo giáo viên:", e)
        conn.rollback()
        return None
    finally:
        conn.close()


def update_teacher(teacher_id, data):
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Teachers WHERE TeacherID = %s", (teacher_id,))
        row = cursor.fetchone()
        if not row:
            return False
        user_id = row[0]

        if data.get('Username'):
            cursor.execute("SELECT UserID FROM Users WHERE Username = %s AND UserID != %s", (data['Username'], user_id))
            existing = cursor.fetchone()
            if existing:
                print(f"Username đã tồn tại cho tài khoản khác: {data['Username']}")
                return False
            cursor.execute("UPDATE Users SET Username = %s WHERE UserID = %s", (data['Username'], user_id))

        if data.get('Password'):
            cursor.execute("UPDATE Users SET Password = %s WHERE UserID = %s", (data['Password'], user_id))

        sql = "UPDATE Teachers SET FullName = %s, Gender = %s, Phone = %s, Email = %s WHERE TeacherID = %s"
        cursor.execute(sql, (
            data['FullName'],
            data['Gender'],
            data['Phone'],
            data['Email'],
            teacher_id
        ))
        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi cập nhật giáo viên:", e)
        conn.rollback()
        return False
    finally:
        conn.close()


def delete_teacher(teacher_id):
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Teachers WHERE TeacherID = %s", (teacher_id,))
        row = cursor.fetchone()
        user_id = row[0] if row else None

        cursor.execute("DELETE FROM Teachers WHERE TeacherID = %s", (teacher_id,))
        if user_id:
            cursor.execute("DELETE FROM Users WHERE UserID = %s", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi xóa giáo viên:", e)
        conn.rollback()
        return False
    finally:
        conn.close()


def get_total_teachers():
    """Lấy tổng số giáo viên"""
    conn = get_connection()
    if conn is None:
        return 0

    try:
        cursor = conn.cursor()
        sql = "SELECT COUNT(*) FROM Users WHERE Role = 'Teacher'"
        cursor.execute(sql)
        result = cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        print("Lỗi khi lấy tổng số giáo viên:", e)
        return 0
    finally:
        conn.close()

def get_total_classes():
    """Lấy tổng số lớp học"""
    conn = get_connection()
    if conn is None:
        return 0

    try:
        cursor = conn.cursor()
        sql = "SELECT COUNT(*) FROM Classes"
        cursor.execute(sql)
        result = cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        print("Lỗi khi lấy tổng số lớp:", e)
        return 0
    finally:
        conn.close()