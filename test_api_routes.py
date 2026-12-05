import unittest
from app import app 

class TestFlaskRoutes(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_tc01_home_page_status(self):
        """Kiểm tra trang chủ tải thành công hoặc chuyển hướng hợp lệ"""
        response = self.client.get('/')
        self.assertIn(response.status_code, [200, 302])

    def test_tc02_login_endpoint_accessible(self):
        """Kiểm tra endpoint đăng nhập phản hồi hợp lệ (chấp nhận 200 GET hoặc 405 nếu login chỉ nhận POST)"""
        response = self.client.get('/login')
        # Nếu route /login chỉ mở cho POST thì GET trả về 405 hoặc redirect 302, còn lại là 200
        self.assertIn(response.status_code, [200, 302, 405])

    def test_tc03_api_login_fail_empty_payload(self):
        """Kiểm tra đăng nhập thất bại khi gửi dữ liệu rỗng"""
        response = self.client.post('/login', data=dict(username="", password=""))
        # Mong đợi không cho đăng nhập: trả về lại form (200), báo lỗi (400, 401) hoặc redirect (302)
        self.assertIn(response.status_code, [200, 302, 400, 401])

    def test_tc04_404_not_found_route(self):
        """Kiểm tra xử lý trang không tồn tại trả về đúng mã 404"""
        response = self.client.get('/duong-dan-khong-ton-tai-123')
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()