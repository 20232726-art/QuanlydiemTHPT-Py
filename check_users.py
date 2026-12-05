from models.db_config import get_connection

conn = get_connection()
if conn:
    cursor = conn.cursor()
    
    print("=== Users trong database ===")
    cursor.execute("SELECT UserID, Username, Password, Role FROM Users")
    for row in cursor.fetchall():
        print(f"- {row[1]} / {row[2]} ({row[3]})")
    
    conn.close()
else:
    print("Không thể kết nối database")
