from models.grade_model import get_grades_by_class

# Test getting grades
class_id = '10A1'
subject_id = 'TOAN01'

grades = get_grades_by_class(class_id, subject_id)

print(f"=== Dữ liệu điểm cho lớp {class_id}, môn {subject_id} ===")
print(f"Số học sinh: {len(grades)}")
if grades:
    print("\nDữ liệu đầu tiên:")
    print(grades[0])
    print(f"\nCác cột: {list(grades[0].keys())}")
else:
    print("Không có dữ liệu")
