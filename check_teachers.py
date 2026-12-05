from models.db_config import get_connection

conn = get_connection()
if conn:
    cursor = conn.cursor()
    
    print("=== Schema bảng Teachers ===")
    cursor.execute("""
        SELECT COLUMN_NAME, DATA_TYPE 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME = 'Teachers'
    """)
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"- {row[0]}: {row[1]}")
    else:
        print("Bảng Teachers không tồn tại")
    
    print("\n=== Dữ liệu bảng Teachers ===")
    try:
        cursor.execute("SELECT * FROM Teachers LIMIT 5")
        for row in cursor.fetchall():
            print(row)
    except Exception as e:
        print(f"Lỗi: {e}")
    
    conn.close()
else:
    print("Không thể kết nối database")
