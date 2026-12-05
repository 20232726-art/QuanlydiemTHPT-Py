from models.db_config import get_connection

conn = get_connection()
if conn:
    cursor = conn.cursor()
    
    # Kiểm tra schema của bảng Students
    print("=== Schema bảng Students ===")
    cursor.execute("""
        SELECT COLUMN_NAME, DATA_TYPE 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME = 'Students'
    """)
    for row in cursor.fetchall():
        print(f"- {row[0]}: {row[1]}")
    
    # Kiểm tra schema của bảng Grades
    print("\n=== Schema bảng Grades ===")
    cursor.execute("""
        SELECT COLUMN_NAME, DATA_TYPE 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME = 'Grades'
    """)
    for row in cursor.fetchall():
        print(f"- {row[0]}: {row[1]}")
    
    # Kiểm tra dữ liệu trong Students
    print("\n=== Dữ liệu bảng Students ===")
    cursor.execute("SELECT * FROM Students LIMIT 5")
    for row in cursor.fetchall():
        print(row)
    
    conn.close()
else:
    print("Không thể kết nối database")
