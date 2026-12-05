from datetime import datetime
from .db_config import get_connection

def get_grades_by_class(class_id, subject_id):
    """
    Lấy danh sách điểm của lớp theo môn học.
    Nếu học sinh chưa có bản ghi điểm, vẫn trả về học sinh với giá trị điểm trống.
    """
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT s.StudentID, s.FullName,
               g.GradeID, g.OralTest, g.FifteenMinTest1, g.FifteenMinTest2,
               g.OneHourTest1, g.OneHourTest2, g.FinalTest, g.AverageScore
        FROM Students s
        LEFT JOIN Grades g ON s.StudentID = g.StudentID AND g.SubjectID = %s
        WHERE s.ClassID = %s
        ORDER BY s.FullName
        """
        cursor.execute(sql, (subject_id, class_id))
        rows = cursor.fetchall()

        grades = []
        for row in rows:
            oral = row[3]
            fifteen1 = row[4]
            final = row[8]
            average = None
            if oral is not None and fifteen1 is not None and final is not None:
                average = round((oral * 0.1) + (fifteen1 * 0.2) + (final * 0.7), 1)

            grade = {
                'StudentID': row[0],
                'FullName': row[1],
                'GradeID': row[2],
                'OralTest': oral,
                'FifteenMinTest1': fifteen1,
                'FifteenMinTest2': row[5],
                'OneHourTest1': row[6],
                'OneHourTest2': row[7],
                'FinalTest': final,
                'AverageScore': average
            }
            grades.append(grade)

        return grades
    except Exception as e:
        print("Lỗi khi lấy danh sách điểm:", e)
        return []
    finally:
        conn.close()

def update_grade(student_id, subject_id, scores):
    """
    Cập nhật hoặc tạo mới bản ghi điểm và tính điểm trung bình môn theo trọng số 10-20-70.
    scores: dictionary chứa Score1 (10%), Score2 (20%), Score3 (70%)
    """
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        
        updates = {
            'OralTest': None,        
            'FifteenMinTest1': None,  
            'FinalTest': None         
        }
        if 'Score1' in scores:
            updates['OralTest'] = scores['Score1']
        if 'Score2' in scores:
            updates['FifteenMinTest1'] = scores['Score2']
        if 'Score3' in scores:
            updates['FinalTest'] = scores['Score3']
        
        if all(value is None for value in updates.values()):
            return False
        
        sql_select = """
        SELECT OralTest, FifteenMinTest1, FifteenMinTest2, OneHourTest1, OneHourTest2, FinalTest
        FROM Grades
        WHERE StudentID = %s AND SubjectID = %s
        """
        cursor.execute(sql_select, (student_id, subject_id))
        row = cursor.fetchone()

        if row:
            current_values = {
                'OralTest': row[0],
                'FifteenMinTest1': row[1],
                'FifteenMinTest2': row[2],
                'OneHourTest1': row[3],
                'OneHourTest2': row[4],
                'FinalTest': row[5]
            }
            current_values.update({k: v for k, v in updates.items() if v is not None})

            # Tính toán ĐTB Môn theo trọng số
            score_10 = current_values.get('OralTest')
            score_20 = current_values.get('FifteenMinTest1')
            score_70 = current_values.get('FinalTest')
            
            if score_10 is not None and score_20 is not None and score_70 is not None:
                average = round((score_10 * 0.1) + (score_20 * 0.2) + (score_70 * 0.7), 1)
            else:
                average = None

            sql_update = """
            UPDATE Grades
            SET OralTest = %s, FifteenMinTest1 = %s, FifteenMinTest2 = %s,
                OneHourTest1 = %s, OneHourTest2 = %s, FinalTest = %s, AverageScore = %s
            WHERE StudentID = %s AND SubjectID = %s
            """
            cursor.execute(sql_update, (
                current_values['OralTest'],
                current_values['FifteenMinTest1'],
                current_values['FifteenMinTest2'],
                current_values['OneHourTest1'],
                current_values['OneHourTest2'],
                current_values['FinalTest'],
                average,
                student_id,
                subject_id
            ))
        else:
            current_values = {
                'OralTest': updates['OralTest'],
                'FifteenMinTest1': updates['FifteenMinTest1'],
                'FifteenMinTest2': None,
                'OneHourTest1': None,
                'OneHourTest2': None,
                'FinalTest': updates['FinalTest']
            }
            
            # Tính toán ĐTB Môn theo trọng số
            score_10 = current_values.get('OralTest')
            score_20 = current_values.get('FifteenMinTest1')
            score_70 = current_values.get('FinalTest')
            
            if score_10 is not None and score_20 is not None and score_70 is not None:
                average = round((score_10 * 0.1) + (score_20 * 0.2) + (score_70 * 0.7), 1)
            else:
                average = None

            sql_insert = """
            INSERT INTO Grades (StudentID, SubjectID, OralTest, FifteenMinTest1, FifteenMinTest2,
                                OneHourTest1, OneHourTest2, FinalTest, AverageScore)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql_insert, (
                student_id,
                subject_id,
                current_values['OralTest'],
                current_values['FifteenMinTest1'],
                current_values['FifteenMinTest2'],
                current_values['OneHourTest1'],
                current_values['OneHourTest2'],
                current_values['FinalTest'],
                average
            ))
        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi cập nhật điểm:", e)
        return False
    finally:
        conn.close()




def get_grades_by_student(student_id):
    """Lấy điểm của một học sinh theo tất cả môn học."""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT sub.SubjectID, sub.SubjectName,
               g.OralTest, g.FifteenMinTest1, g.FifteenMinTest2,
               g.OneHourTest1, g.OneHourTest2, g.FinalTest, g.AverageScore
        FROM Subjects sub
        LEFT JOIN Grades g ON sub.SubjectID = g.SubjectID AND g.StudentID = %s
        ORDER BY sub.SubjectName
        """
        cursor.execute(sql, (student_id,))
        rows = cursor.fetchall()

        grades = []
        for row in rows:
            oral = row[2]
            fifteen1 = row[3]
            final = row[7]
            average = None
            if oral is not None and fifteen1 is not None and final is not None:
                average = round((oral * 0.1) + (fifteen1 * 0.2) + (final * 0.7), 1)

            grade = {
                'SubjectID': row[0],
                'SubjectName': row[1],
                'OralTest': oral,
                'FifteenMinTest1': fifteen1,
                'FifteenMinTest2': row[4],
                'OneHourTest1': row[5],
                'OneHourTest2': row[6],
                'FinalTest': final,
                'AverageScore': average
            }
            grades.append(grade)

        return grades
    except Exception as e:
        print("Lỗi khi lấy điểm học sinh:", e)
        return []
    finally:
        conn.close()


def compute_student_average(grades):
    """Tính điểm trung bình học kỳ chỉ khi đã có ĐTB môn cho tất cả các môn."""
    if not grades:
        return None

    # Nếu có môn nào chưa có điểm trung bình, không tính học kỳ.
    for g in grades:
        if g.get('AverageScore') is None:
            return None

    total = sum(g['AverageScore'] for g in grades)
    return total / len(grades)


def get_academic_rank(average_score):
    """Xác định xếp loại học lực theo điểm TB học kỳ."""
    if average_score is None:
        return 'Chưa có'
    if average_score > 8:
        return 'Giỏi'
    if average_score >= 6.5:
        return 'Khá'
    if average_score >= 4:
        return 'Trung bình'
    return 'Yếu'


def get_all_subjects():
    """Lấy danh sách tất cả môn học"""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = "SELECT SubjectID, SubjectName, Coefficient FROM Subjects"
        cursor.execute(sql)
        rows = cursor.fetchall()

        subjects = []
        for row in rows:
            subject = {
                'SubjectID': row[0],
                'SubjectName': row[1],
                'Coefficient': row[2]
            }
            subjects.append(subject)

        return subjects
    except Exception as e:
        print("Lỗi khi lấy danh sách môn học:", e)
        return []
    finally:
        conn.close()


def get_subjects_for_teacher(teacher_id):
    """Lấy danh sách môn học mà giáo viên được phân công dạy."""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT DISTINCT s.SubjectID, s.SubjectName
        FROM TeachingAssignments ta
        JOIN Subjects s ON ta.SubjectID = s.SubjectID
        WHERE ta.TeacherID = %s
        ORDER BY s.SubjectName
        """
        cursor.execute(sql, (teacher_id,))
        rows = cursor.fetchall()

        subjects = []
        for row in rows:
            subjects.append({
                'SubjectID': row[0],
                'SubjectName': row[1]
            })
        return subjects
    except Exception as e:
        print("Lỗi khi lấy môn học cho giáo viên:", e)
        return []
    finally:
        conn.close()


def get_classes_for_teacher_subject(teacher_id, subject_id):
    """Lấy danh sách lớp mà giáo viên được phân công dạy môn học cụ thể."""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT DISTINCT c.ClassID, c.ClassName, c.GradeLevel
        FROM TeachingAssignments ta
        JOIN Classes c ON ta.ClassID = c.ClassID
        WHERE ta.TeacherID = %s AND ta.SubjectID = %s
        ORDER BY c.ClassName
        """
        cursor.execute(sql, (teacher_id, subject_id))
        rows = cursor.fetchall()

        classes = []
        for row in rows:
            classes.append({
                'ClassID': row[0],
                'ClassName': row[1],
                'GradeLevel': row[2]
            })
        return classes
    except Exception as e:
        print("Lỗi khi lấy lớp cho giáo viên và môn học:", e)
        return []
    finally:
        conn.close()


def is_teacher_assigned_to_class_subject(teacher_id, class_id, subject_id):
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        sql = "SELECT 1 FROM TeachingAssignments WHERE TeacherID = %s AND ClassID = %s AND SubjectID = %s"
        cursor.execute(sql, (teacher_id, class_id, subject_id))
        return cursor.fetchone() is not None
    except Exception as e:
        print("Lỗi khi kiểm tra phân công giáo viên:", e)
        return False
    finally:
        conn.close()


def get_teaching_assignments_for_class(class_id):
    """Lấy danh sách phân công theo lớp."""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT ta.AssignmentID, ta.TeacherID, ta.ClassID, ta.SubjectID, ta.IsHomeroomTeacher,
               t.FullName AS TeacherName, s.SubjectName
        FROM TeachingAssignments ta
        LEFT JOIN Teachers t ON ta.TeacherID = t.TeacherID
        LEFT JOIN Subjects s ON ta.SubjectID = s.SubjectID
        WHERE ta.ClassID = %s
        ORDER BY s.SubjectName
        """
        cursor.execute(sql, (class_id,))
        rows = cursor.fetchall()

        assignments = []
        for row in rows:
            assignments.append({
                'AssignmentID': row[0],
                'TeacherID': row[1],
                'ClassID': row[2],
                'SubjectID': row[3],
                'IsHomeroomTeacher': bool(row[4]),
                'TeacherName': row[5],
                'SubjectName': row[6]
            })
        return assignments
    except Exception as e:
        print("Lỗi khi lấy phân công theo lớp:", e)
        return []
    finally:
        conn.close()


def save_teaching_assignments(class_id, homeroom_teacher_id, assignments):
    """Lưu phân công giảng dạy cho lớp."""
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM TeachingAssignments WHERE ClassID = %s", (class_id,))

        homeroom_assigned = False
        for subject_id, teacher_id in assignments.items():
            if not homeroom_assigned and teacher_id == homeroom_teacher_id:
                is_homeroom = 1
                homeroom_assigned = True
            else:
                is_homeroom = 0
            cursor.execute(
                "INSERT INTO TeachingAssignments (TeacherID, ClassID, SubjectID, IsHomeroomTeacher) VALUES (%s, %s, %s, %s)",
                (teacher_id, class_id, subject_id, is_homeroom)
            )

        conn.commit()
        return True
    except Exception as e:
        print("Lỗi khi lưu phân công giảng dạy:", e)
        return False
    finally:
        conn.close()


def get_teacher_assignment_notifications(teacher_id):
    """Tạo dữ liệu thông báo phân công cho giáo viên."""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT ta.ClassID, c.ClassName, ta.SubjectID, s.SubjectName, ta.IsHomeroomTeacher
        FROM TeachingAssignments ta
        JOIN Classes c ON ta.ClassID = c.ClassID
        JOIN Subjects s ON ta.SubjectID = s.SubjectID
        WHERE ta.TeacherID = %s
        ORDER BY ta.IsHomeroomTeacher DESC, c.ClassName, s.SubjectName
        """
        cursor.execute(sql, (teacher_id,))
        rows = cursor.fetchall()

        notices = []
        notice_date = datetime.now().strftime('%d/%m/%Y')
        for row in rows:
            class_name = row[1]
            subject_name = row[3]
            is_homeroom = bool(row[4])
            if is_homeroom:
                text = f"Bạn được phân công Chủ nhiệm lớp {class_name}."
            else:
                text = f"Bạn được phân công dạy {subject_name} lớp {class_name}."
            notices.append({
                'date': notice_date,
                'text': text
            })
        return notices
    except Exception as e:
        print("Lỗi khi lấy thông báo phân công giáo viên:", e)
        return []
    finally:
        conn.close()


def get_teachers_by_subject(subject_id):
    """Lấy danh sách giáo viên đã được phân công dạy môn học đó."""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT DISTINCT t.TeacherID, t.FullName
        FROM TeachingAssignments ta
        JOIN Teachers t ON ta.TeacherID = t.TeacherID
        WHERE ta.SubjectID = %s
        ORDER BY t.FullName
        """
        cursor.execute(sql, (subject_id,))
        rows = cursor.fetchall()

        teachers = []
        for row in rows:
            teachers.append({
                'TeacherID': row[0],
                'FullName': row[1]
            })
        return teachers
    except Exception as e:
        print("Lỗi khi lấy giáo viên theo môn học:", e)
        return []
    finally:
        conn.close()


def get_all_grades():
    """Lấy danh sách tất cả điểm"""
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        sql = """
        SELECT g.GradeID, g.StudentID, s.FullName, g.OralTest, g.FifteenMinTest1, g.FifteenMinTest2,
               g.OneHourTest1, g.OneHourTest2, g.FinalTest, g.AverageScore, g.SubjectID
        FROM Grades g
        JOIN Students s ON g.StudentID = s.StudentID
        """
        cursor.execute(sql)
        rows = cursor.fetchall()

        grades = []
        for row in rows:
            grade = {
                'GradeID': row[0],
                'StudentID': row[1],
                'FullName': row[2],
                'OralTest': row[3],
                'FifteenMinTest1': row[4],
                'FifteenMinTest2': row[5],
                'OneHourTest1': row[6],
                'OneHourTest2': row[7],
                'FinalTest': row[8],
                'AverageScore': row[9],
                'SubjectID': row[10]
            }
            grades.append(grade)

        return grades
    except Exception as e:
        print("Lỗi khi lấy danh sách điểm:", e)
        return []
    finally:
        conn.close()