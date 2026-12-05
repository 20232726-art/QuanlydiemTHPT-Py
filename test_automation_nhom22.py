import unittest
from werkzeug.security import generate_password_hash, check_password_hash

# ==========================================
# 1. KHAI BÁO CÁC HÀM NGHIỆP VỤ (BUSINESS LOGIC)
# ==========================================

def verify_password(raw_pwd, hashed_pwd):
    if raw_pwd is None or hashed_pwd is None or raw_pwd == "":
        return False
    try:
        return check_password_hash(hashed_pwd, raw_pwd)
    except Exception:
        return False

def validate_date_of_birth(dob):
    if not dob:
        raise ValueError("Ngày sinh không được để trống")
    try:
        year = int(dob.split("-")[0])
    except Exception:
        raise ValueError("Định dạng ngày sinh không hợp lệ")
    if year > 2026:
        raise ValueError("Ngày sinh không thể ở tương lai")
    age = 2026 - year
    return age >= 15

def calculate_avg_score(m, p15, t1, hk):
    scores = [m, p15, t1, hk]
    if any(x is None for x in scores):
        raise ValueError("Điểm thành phần không được để trống")
    if any(x < 0.0 or x > 10.0 for x in scores):
        raise ValueError("Điểm phải nằm trong khoảng 0 đến 10")
    total = m + p15 + t1 * 2 + hk * 3
    return round(total / 7.0, 1)

def get_academic_rank(avg_score):
    if avg_score is None:
        raise ValueError("Điểm không được để trống")
    if avg_score < 0.0 or avg_score > 10.0:
        raise ValueError("Điểm trung bình không hợp lệ")
    if avg_score >= 8.0:
        return "Giỏi"
    elif avg_score >= 6.5:
        return "Khá"
    elif avg_score >= 5.0:
        return "Trung bình"
    else:
        return "Yếu"

def calculate_pass_rate(grades_list):
    if grades_list is None:
        raise ValueError("Dữ liệu đầu vào không được để trống")
    if len(grades_list) == 0:
        raise ZeroDivisionError("Danh sách điểm rỗng, không thể chia cho 0")
    passed_count = sum(1 for g in grades_list if g >= 5.0)
    return round((passed_count / len(grades_list)) * 100.0, 1)


# ==========================================
# 2. BỘ TEST TỰ ĐỘNG HÓA (30 TEST CASES)
# ==========================================

class TestAutomationNhom22(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.valid_hash = generate_password_hash("Tuyen@123")

    # FN_AUTH_01: verify_password (6 TCs)
    def test_tc01_auth_correct_password(self):
        self.assertTrue(verify_password("Tuyen@123", self.valid_hash))

    def test_tc02_auth_wrong_password(self):
        self.assertFalse(verify_password("SaiPass123", self.valid_hash))

    def test_tc03_auth_case_sensitivity(self):
        self.assertFalse(verify_password("tuyen@123", self.valid_hash))

    def test_tc04_auth_empty_password(self):
        self.assertFalse(verify_password("", self.valid_hash))

    def test_tc05_auth_null_hash(self):
        self.assertFalse(verify_password("Tuyen@123", None))

    def test_tc06_auth_invalid_hash_string(self):
        self.assertFalse(verify_password("Tuyen@123", "invalid_hash_format"))

    # FN_STU_01: validate_date_of_birth (6 TCs)
    def test_tc07_dob_age_15_boundary(self):
        self.assertTrue(validate_date_of_birth("2011-05-10"))

    def test_tc08_dob_age_16_normal(self):
        self.assertTrue(validate_date_of_birth("2010-08-15"))

    def test_tc09_dob_age_14_underage(self):
        self.assertFalse(validate_date_of_birth("2012-01-01"))

    def test_tc10_dob_age_18_normal(self):
        self.assertTrue(validate_date_of_birth("2008-09-05"))

    def test_tc11_dob_empty_exception(self):
        with self.assertRaises(ValueError):
            validate_date_of_birth("")

    def test_tc12_dob_future_date_exception(self):
        with self.assertRaises(ValueError):
            validate_date_of_birth("2028-12-12")

    # FN_GRA_01: calculate_avg_score (6 TCs)
    def test_tc13_avg_score_normal(self):
        self.assertEqual(calculate_avg_score(8.0, 7.0, 8.5, 9.0), 8.4)

    def test_tc14_avg_score_boundary_max(self):
        self.assertEqual(calculate_avg_score(10.0, 10.0, 10.0, 10.0), 10.0)

    def test_tc15_avg_score_boundary_min(self):
        self.assertEqual(calculate_avg_score(0.0, 0.0, 0.0, 0.0), 0.0)

    def test_tc16_avg_score_rounding(self):
        self.assertEqual(calculate_avg_score(6.5, 7.0, 6.0, 7.5), 6.9)

    def test_tc17_avg_score_missing_value_exception(self):
        with self.assertRaises(ValueError):
            calculate_avg_score(8.0, None, 7.5, 9.0)

    def test_tc18_avg_score_out_of_range_exception(self):
        with self.assertRaises(ValueError):
            calculate_avg_score(8.0, 11.0, 7.0, 9.0)

    # FN_GRA_02: get_academic_rank (6 TCs)
    def test_tc19_rank_gioi_boundary(self):
        self.assertEqual(get_academic_rank(8.0), "Giỏi")

    def test_tc20_rank_kha_boundary(self):
        self.assertEqual(get_academic_rank(7.9), "Khá")

    def test_tc21_rank_yeu_boundary(self):
        self.assertEqual(get_academic_rank(4.9), "Yếu")

    def test_tc22_rank_trung_binh_normal(self):
        self.assertEqual(get_academic_rank(5.5), "Trung bình")

    def test_tc23_rank_negative_score_exception(self):
        with self.assertRaises(ValueError):
            get_academic_rank(-0.5)

    def test_tc24_rank_null_score_exception(self):
        with self.assertRaises(ValueError):
            get_academic_rank(None)

    # FN_REP_01: calculate_pass_rate (6 TCs)
    def test_tc25_pass_rate_100_percent_boundary(self):
        self.assertEqual(calculate_pass_rate([8.0, 7.5, 6.0, 9.0]), 100.0)

    def test_tc26_pass_rate_0_percent_boundary(self):
        self.assertEqual(calculate_pass_rate([4.5, 3.0, 2.0, 4.0]), 0.0)

    def test_tc27_pass_rate_rounding_fraction(self):
        self.assertEqual(calculate_pass_rate([8.0, 6.5, 4.0, 5.0, 3.5, 7.0]), 66.7)

    def test_tc28_pass_rate_50_percent_normal(self):
        self.assertEqual(calculate_pass_rate([5.0, 4.9]), 50.0)

    def test_tc29_pass_rate_empty_list_exception(self):
        with self.assertRaises(ZeroDivisionError):
            calculate_pass_rate([])

    def test_tc30_pass_rate_null_input_exception(self):
        with self.assertRaises(ValueError):
            calculate_pass_rate(None)

if __name__ == '__main__':
    unittest.main()