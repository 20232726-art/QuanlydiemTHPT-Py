# KẾ HOẠCH TRIỂN KHAI BACKEND - ĐỒ ÁN QUẢN LÝ ĐIỂM THPT (PYTHON FLASK & MYSQL)

## MỤC TIÊU CỦA GIAI ĐOẠN NÀY
Chuyển đổi 13 trang giao diện tĩnh (HTML/CSS) thành một Web Application động (Dynamic Web App) sử dụng framework Flask của Python, kết nối với CSDL MySQL qua thư viện `mysql-connector-python`. Áp dụng kiến trúc MVC cơ bản, code chuẩn mực cấp độ sinh viên.

---

## CÁC GIAI ĐOẠN THỰC HIỆN (PHASES)

### Phase 1: Cấu hình Môi trường & Sắp xếp Thư mục (Setup & Structure)
* **Tác vụ 1:** Cài đặt dependency (`pip install -r requirements.txt`).
* **Tác vụ 2:** Tổ chức lại thư mục dự án theo chuẩn Web App:
    * Tạo thư mục `templates/`: Di chuyển toàn bộ 13 file `.html` vào đây.
    * Tạo thư mục `static/`: Chứa CSS, JS, Images (nếu có tách file riêng).
    * Tạo thư mục `models/`: Chứa các file Python xử lý SQL.
    * Tạo file `app.py` ở thư mục gốc (đóng vai trò là Server và Controller chính).

### Phase 2: Xây dựng tầng Model (Xử lý Cơ sở dữ liệu)
*Mục tiêu: Viết các hàm Python chứa lệnh SQL (SELECT, INSERT, UPDATE, DELETE) dùng `mysql-connector-python`.*
* **Tác vụ 1:** Viết file `models/db_config.py` cấu hình kết nối MySQL.
* **Tác vụ 2:** Viết file `models/user_model.py`:
    * Hàm `check_login(username, password)`: Truy vấn bảng `Users` trả về Role (Admin/Teacher/Student).
* **Tác vụ 3:** Viết file `models/student_model.py`:
    * Hàm `get_all_students()`: JOIN bảng `Students` và `Classes`.
    * Hàm `add_student(data)`: Thực thi INSERT INTO.
* **Tác vụ 4:** Viết file `models/grade_model.py`:
    * Hàm `get_grades_by_class(class_id, subject_id)`: Lấy danh sách điểm.
    * Hàm `update_grade(student_id, subject_id, scores)`: Cập nhật điểm và tính điểm trung bình (AverageScore).

### Phase 3: Xây dựng tầng Controller (Routing trong Flask)
*Mục tiêu: Viết các route (`@app.route`) trong file `app.py` để nhận request, gọi Model và render View.*
* **Tác vụ 1:** Viết Route `/login`: Xử lý form đăng nhập (POST), lưu trạng thái người dùng bằng `session`, điều hướng (redirect) đúng trang theo Role.
* **Tác vụ 2:** Viết các Route cho Admin:
    * `/admin/dashboard`: Trả về `admin_dashboard_home.html`.
    * `/admin/students`: Gọi `get_all_students()` và render `admin_students.html`.
* **Tác vụ 3:** Viết các Route cho Giáo viên:
    * `/teacher/grades`: Hiển thị danh sách học sinh để nhập điểm.
    * `/teacher/save_grades` (POST): Nhận dữ liệu điểm từ form và gọi `update_grade()`.
* **Tác vụ 4:** Viết Route cho Học sinh:
    * `/student/dashboard`: Lấy điểm của user đang đăng nhập và render `student_dashboard.html`.

### Phase 4: Cập nhật tầng View (Tích hợp Jinja2)
*Mục tiêu: Thay thế dữ liệu "cứng" (hardcode) trong HTML tĩnh bằng các biến động của Flask (Jinja2).*
* **Tác vụ 1:** Dùng cú pháp `{{ bien_python }}` để hiển thị Tên người dùng đang đăng nhập lên Header.
* **Tác vụ 2:** Dùng vòng lặp `{% for item in list %}` để tự động sinh ra các dòng `<tr>` trong bảng Quản lý học sinh, bảng Nhập điểm của giáo viên, và Bảng điểm của học sinh.
* **Tác vụ 3:** Xử lý các Form HTML: Đảm bảo thẻ `<form>` có đúng thuộc tính `action="/ten_route"` và `method="POST"`, gắn thuộc tính `name=""` cho các ô input để Python bắt được dữ liệu.

---

## 💡 PROMPT DÀNH CHO COPILOT / AI ASSISTANT
*(Bạn hãy copy dòng dưới đây dán vào Copilot khi bắt đầu làm)*
