from .db_config import get_connection


def get_all_school_years():
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = "SELECT YearID, YearName FROM SchoolYears ORDER BY YearID DESC"
        cursor.execute(sql)
        rows = cursor.fetchall()

        years = []
        for row in rows:
            years.append({
                'YearID': row[0],
                'YearName': row[1]
            })
        return years
    except Exception as e:
        print('Lỗi khi lấy danh sách năm học:', e)
        return []
    finally:
        conn.close()


def get_all_semesters():
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = "SELECT SemesterID, SemesterName FROM Semesters ORDER BY SemesterID"
        cursor.execute(sql)
        rows = cursor.fetchall()

        semesters = []
        for row in rows:
            semesters.append({
                'SemesterID': row[0],
                'SemesterName': row[1]
            })
        return semesters
    except Exception as e:
        print('Lỗi khi lấy danh sách học kỳ:', e)
        return []
    finally:
        conn.close()


def get_current_school_year():
    years = get_all_school_years()
    return years[0]['YearID'] if years else None


def get_homeroom_class_for_teacher(teacher_id):
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = "SELECT ClassID FROM TeachingAssignments WHERE TeacherID = %s AND IsHomeroomTeacher = 1"
        cursor.execute(sql, (teacher_id,))
        row = cursor.fetchone()
        return row[0] if row else None
    except Exception as e:
        print('Lỗi khi lấy lớp chủ nhiệm:', e)
        return None
    finally:
        conn.close()


def get_students_with_conduct(class_id, semester_id, year_id):
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT s.StudentID, s.FullName, c.ClassName,
               co.ConductType, co.TeacherRemarks
        FROM Students s
        JOIN Classes c ON s.ClassID = c.ClassID
        LEFT JOIN Conduct co ON s.StudentID = co.StudentID AND co.SemesterID = %s AND co.YearID = %s
        WHERE s.ClassID = %s
        ORDER BY s.FullName
        """
        cursor.execute(sql, (semester_id, year_id, class_id))
        rows = cursor.fetchall()

        students = []
        for row in rows:
            students.append({
                'StudentID': row[0],
                'FullName': row[1],
                'ClassName': row[2],
                'ConductType': row[3],
                'TeacherRemarks': row[4]
            })
        return students
    except Exception as e:
        print('Lỗi khi lấy danh sách học sinh và hạnh kiểm:', e)
        return []
    finally:
        conn.close()


def save_conduct(student_id, semester_id, year_id, conduct_type, teacher_remarks):
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        sql_select = "SELECT ConductID FROM Conduct WHERE StudentID = %s AND SemesterID = %s AND YearID = %s"
        cursor.execute(sql_select, (student_id, semester_id, year_id))
        row = cursor.fetchone()

        if row:
            sql_update = """
            UPDATE Conduct
            SET ConductType = %s, AcademicRank = %s, TeacherRemarks = %s
            WHERE StudentID = %s AND SemesterID = %s AND YearID = %s
            """
            cursor.execute(sql_update, (
                conduct_type,
                None,
                teacher_remarks,
                student_id,
                semester_id,
                year_id
            ))
        else:
            sql_insert = """
            INSERT INTO Conduct (StudentID, SemesterID, YearID, ConductType, AcademicRank, TeacherRemarks)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql_insert, (
                student_id,
                semester_id,
                year_id,
                conduct_type,
                None,
                teacher_remarks
            ))
        conn.commit()
        return True
    except Exception as e:
        print('Lỗi khi lưu hạnh kiểm:', e)
        return False
    finally:
        conn.close()


def get_latest_conduct(student_id):
    conn = get_connection()
    if conn is None:
        return None

    try:
        cursor = conn.cursor()
        sql = """
        SELECT ConductType, AcademicRank, TeacherRemarks, SemesterID, YearID
        FROM Conduct
        WHERE StudentID = %s
        ORDER BY YearID DESC, SemesterID DESC
        LIMIT 1
        """
        cursor.execute(sql, (student_id,))
        row = cursor.fetchone()
        if not row:
            return None

        return {
            'ConductType': row[0],
            'AcademicRank': row[1],
            'TeacherRemarks': row[2],
            'SemesterID': row[3],
            'YearID': row[4]
        }
    except Exception as e:
        print('Lỗi khi lấy hạnh kiểm mới nhất:', e)
        return None
    finally:
        conn.close()
