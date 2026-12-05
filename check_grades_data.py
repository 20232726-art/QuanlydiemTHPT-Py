from models.db_config import get_connection

conn = get_connection()
if conn:
    cursor = conn.cursor()
    
    print("=== Danh sách Môn học ===")
    cursor.execute("SELECT SubjectID, SubjectName FROM Subjects")
    for row in cursor.fetchall():
        print(f"- {row[0]}: {row[1]}")
    
    print("\n=== Danh sách Lớp ===")
    cursor.execute("SELECT ClassID, ClassName FROM Classes")
    for row in cursor.fetchall():
        print(f"- {row[0]}: {row[1]}")
    
    print("\n=== Số lượng Grades trong DB ===")
    cursor.execute("SELECT COUNT(*) FROM Grades")
    print(f"Tổng records: {cursor.fetchone()[0]}")
    
    print("\n=== Một vài grades ===")
    cursor.execute("SELECT g.StudentID, g.SubjectID, s.ClassName FROM Grades g JOIN Students s ON g.StudentID = s.StudentID LIMIT 5")
    for row in cursor.fetchall():
        print(f"- Student: {row[0]}, Subject: {row[1]}, Class: {row[2]}")
    
    conn.close()
else:
    print("Không thể kết nối database")
