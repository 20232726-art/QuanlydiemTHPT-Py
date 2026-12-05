import mysql.connector

host = 'localhost'
port = 3306
user = 'root'
password = '123456'
database_name = 'QuanLyDiem'

def get_connection():
    """Return a connection to the MySQL database."""
    try:
        return mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database_name
        )
    except Exception as e:
        print("Lỗi kết nối MySQL:", e)
        return None
    