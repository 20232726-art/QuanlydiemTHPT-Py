from models.db_config import get_connection

conn = get_connection()
if conn is None:
    print("Không thể kết nối MySQL")
else:
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT StudentID, FullName, ClassID FROM Students")
        students = cursor.fetchall()

        print("--- DANH SÁCH HỌC SINH ĐANG CÓ TRONG DATABASE ---")
        if not students:
            print("Chưa có dữ liệu học sinh nào trong bảng.")
        else:
            for student in students:
                print("Mã HS:", student[0], " | Tên:", student[1], " | Lớp:", student[2])
    except Exception as error:
        print("Lỗi khi truy vấn dữ liệu:", error)
    finally:
        conn.close()