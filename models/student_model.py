from .db_config import get_connection
from . import user_model

def get_all_students():
    """
    Lấy danh sách tất cả học sinh với thông tin lớp
    Trả về list các dictionary
    """
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        # JOIN bảng Students và Classes
        sql = """
        SELECT s.StudentID, s.FullName, s.Birthday, s.Address, c.ClassName
        FROM Students s
        JOIN Classes c ON s.ClassID = c.ClassID
        """
        cursor.execute(sql)
        rows = cursor.fetchall()

        students = []
        for row in rows:
            student = {
                'StudentID': row[0],
                'FullName': row[1],
                'Birthday': row[2],
                'Address': row[3],
                'ClassName': row[4]
            }
            students.append(student)

        return students
    except Exception as e:
        print("Lỗi khi lấy danh sách học sinh:", e)
        return []
    finally:
        conn.close()

def get_total_students():
    """Lấy tổng số học sinh"""
    conn = get_connection()
    if conn is None:
        return 0

    try:
        cursor = conn.cursor()
        sql = "SELECT COUNT(*) FROM Students"
        cursor.execute(sql)
        result = cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        print("Lỗi khi lấy tổng số học sinh:", e)
        return 0
    finally:
        conn.close()

def get_all_classes():
    """Lấy danh sách tất cả lớp học"""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = "SELECT ClassID, ClassName, GradeLevel FROM Classes"
        cursor.execute(sql)
        rows = cursor.fetchall()

        classes = []
        for row in rows:
            cls = {
                'ClassID': row[0],
                'ClassName': row[1],
                'GradeLevel': row[2]
            }
            classes.append(cls)

        return classes
    except Exception as e:
        print("Lỗi khi lấy danh sách lớp:", e)
        return []
    finally:
        conn.close()

def get_students_by_class(class_id):
    """
    Lấy danh sách học sinh theo lớp
    Trả về list các dictionary
    """
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        # JOIN bảng Students và Classes
        sql = """
        SELECT s.StudentID, s.FullName, s.Birthday, s.Address, c.ClassName, s.Gender
        FROM Students s
        JOIN Classes c ON s.ClassID = c.ClassID
        WHERE s.ClassID = %s
        """
        cursor.execute(sql, (class_id,))
        rows = cursor.fetchall()

        students = []
        for row in rows:
            student = {
                'StudentID': row[0],
                'FullName': row[1],
                'Birthday': row[2],  # Dùng 'Birthday' để match với template
                'Address': row[3],
                'ClassName': row[4],
                'Gender': row[5]  # Lấy từ database
            }
            students.append(student)

        return students
    except Exception as e:
        print("Lỗi khi lấy danh sách học sinh theo lớp:", e)
        return []
    finally:
        conn.close()


def get_student_by_username(username):
    """Lấy học sinh theo username đăng nhập."""
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = """
        SELECT s.StudentID, s.FullName, s.ClassID, s.Birthday, s.Address, s.Gender
        FROM Students s
        JOIN Users u ON s.UserID = u.UserID
        WHERE u.Username = %s
        """
        cursor.execute(sql, (username,))
        row = cursor.fetchone()
        if not row:
            return None

        return {
            'StudentID': row[0],
            'FullName': row[1],
            'ClassID': row[2],
            'Birthday': row[3],
            'Address': row[4],
            'Gender': row[5]
        }
    except Exception as e:
        print("Lỗi khi lấy học sinh theo username:", e)
        return None
    finally:
        conn.close()


def _generate_student_id(class_id):
    """Tạo StudentID mới theo định dạng HS_<ClassID>_<XX>"""
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT StudentID FROM Students WHERE ClassID = %s", (class_id,))
        rows = cursor.fetchall()

        max_index = 0
        for row in rows:
            student_id = row[0]
            if student_id and '_' in student_id:
                suffix = student_id.rsplit('_', 1)[-1]
                try:
                    index = int(suffix)
                    if index > max_index:
                        max_index = index
                except ValueError:
                    continue

        return f"HS_{class_id}_{max_index + 1:02d}"
    except Exception as e:
        print("Lỗi khi tạo StudentID:", e)
        return None
    finally:
        conn.close()


def add_student(data):
    """
    Thêm học sinh mới
    data: dictionary chứa thông tin học sinh
    """
    student_id = _generate_student_id(data['ClassID'])
    if not student_id:
        print("Không thể tạo StudentID cho học sinh mới.")
        return False

    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()

        username = student_id.lower()
        password = '123456'
        user_id = user_model.create_user(username, password, 'Student', conn)
        if not user_id:
            print("Không thể tạo tài khoản đăng nhập cho học sinh mới.")
            return False

        sql = """
        INSERT INTO Students (StudentID, FullName, Birthday, Address, ClassID, UserID)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            student_id,
            data['FullName'],
            data['Birthday'],
            data['Address'],
            data['ClassID'],
            user_id
        ))
        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi thêm học sinh:", e)
        conn.rollback()
        return False
    finally:
        conn.close()


def get_student_by_id(student_id):
    """Lấy thông tin học sinh theo StudentID."""
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = "SELECT StudentID, FullName, Birthday, Address, ClassID, UserID FROM Students WHERE StudentID = %s"
        cursor.execute(sql, (student_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return {
            'StudentID': row[0],
            'FullName': row[1],
            'Birthday': row[2],
            'Address': row[3],
            'ClassID': row[4],
            'UserID': row[5]
        }
    except Exception as e:
        print("Lỗi khi lấy học sinh theo ID:", e)
        return None
    finally:
        conn.close()


def update_student(student_id, data):
    """Cập nhật thông tin học sinh."""
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        sql = """
        UPDATE Students
        SET FullName = %s, Birthday = %s, Address = %s, ClassID = %s
        WHERE StudentID = %s
        """
        cursor.execute(sql, (
            data['FullName'],
            data['Birthday'],
            data['Address'],
            data['ClassID'],
            student_id
        ))
        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi cập nhật học sinh:", e)
        conn.rollback()
        return False
    finally:
        conn.close()


def delete_student(student_id):
    """Xóa học sinh và dữ liệu liên quan, bao gồm tài khoản đăng nhập."""
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Students WHERE StudentID = %s", (student_id,))
        row = cursor.fetchone()
        user_id = row[0] if row else None

        # Xóa dữ liệu liên quan trước nếu có khoá ngoại từ Grades hoặc Conduct
        cursor.execute("DELETE FROM Grades WHERE StudentID = %s", (student_id,))
        cursor.execute("DELETE FROM Conduct WHERE StudentID = %s", (student_id,))
        cursor.execute("DELETE FROM Students WHERE StudentID = %s", (student_id,))
        if user_id:
            cursor.execute("DELETE FROM Users WHERE UserID = %s", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi xóa học sinh:", e)
        conn.rollback()
        return False
    finally:
        conn.close()
