from flask import Flask, render_template, request, redirect, url_for, session
from models import user_model, student_model, grade_model, conduct_model
import json

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Thay bằng key bảo mật thực tế

def _get_teacher():
    username = session.get('user')
    if not username:
        return None
    return user_model.get_teacher_by_username(username)

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    role = user_model.check_login(username, password)
    if role:
        session['user'] = username
        session['role'] = role
        
        if role == 'Admin':
            return redirect(url_for('admin_dashboard'))
        elif role == 'Teacher':
            return redirect(url_for('teacher_dashboard'))
        elif role == 'Student':
            return redirect(url_for('student_dashboard'))
    else:
        return render_template('login.html', error='Sai tên đăng nhập hoặc mật khẩu')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# Routes cho Admin
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'role' in session and session['role'] == 'Admin':
        total_students = student_model.get_total_students()
        total_teachers = user_model.get_total_teachers()
        total_classes = user_model.get_total_classes()
        total_subjects = len(grade_model.get_all_subjects())
        
        return render_template('admin_dashboard_home.html', 
                             total_students=total_students,
                             total_teachers=total_teachers,
                             total_classes=total_classes,
                             total_subjects=total_subjects)
    return redirect(url_for('home'))

@app.route('/admin/students')
def admin_students():
    if 'role' in session and session['role'] == 'Admin':
        students = student_model.get_all_students()
        return render_template('admin_students.html', students=students)
    return redirect(url_for('home'))

@app.route('/admin/students/add')
def admin_add_student():
    if 'role' in session and session['role'] == 'Admin':
        classes = student_model.get_all_classes()
        return render_template('admin_add_student.html', classes=classes)
    return redirect(url_for('home'))

@app.route('/admin/students/add', methods=['POST'])
def add_student_post():
    if 'role' in session and session['role'] == 'Admin':
        student_data = {
            'FullName': request.form['FullName'],
            'Birthday': request.form['DateOfBirth'],
            'Address': request.form['Address'],
            'ClassID': request.form['ClassID']
        }
        if student_model.add_student(student_data):
            return redirect(url_for('admin_students'))
        return render_template('admin_add_student.html', classes=student_model.get_all_classes(), error='Không thêm được học sinh. Vui lòng thử lại.')
    return redirect(url_for('home'))

@app.route('/admin/students/edit/<student_id>', methods=['GET', 'POST'])
def admin_edit_student(student_id):
    if 'role' in session and session['role'] == 'Admin':
        student = student_model.get_student_by_id(student_id)
        if not student:
            return redirect(url_for('admin_students'))

        classes = student_model.get_all_classes()
        if request.method == 'POST':
            student_data = {
                'FullName': request.form['FullName'],
                'Birthday': request.form['DateOfBirth'],
                'Address': request.form['Address'],
                'ClassID': request.form['ClassID']
            }
            if student_model.update_student(student_id, student_data):
                return redirect(url_for('admin_students'))
            return render_template(
                'admin_add_student.html',
                classes=classes,
                student=student,
                error='Không cập nhật được học sinh. Vui lòng thử lại.',
                action_url=url_for('admin_edit_student', student_id=student_id),
                submit_label='💾 Cập nhật Hồ sơ Học sinh',
                form_title='Cập nhật Hồ sơ Học sinh'
            )

        return render_template(
            'admin_add_student.html',
            classes=classes,
            student=student,
            action_url=url_for('admin_edit_student', student_id=student_id),
            submit_label='💾 Cập nhật Hồ sơ Học sinh',
            form_title='Cập nhật Hồ sơ Học sinh'
        )

@app.route('/admin/students/delete/<student_id>', methods=['POST'])
def admin_delete_student(student_id):
    if 'role' in session and session['role'] == 'Admin':
        student_model.delete_student(student_id)
        return redirect(url_for('admin_students'))
    return redirect(url_for('home'))

@app.route('/admin/teachers')
def admin_teachers():
    if 'role' in session and session['role'] == 'Admin':
        teachers = user_model.get_all_teachers()
        return render_template('admin_teachers.html', teachers=teachers)
    return redirect(url_for('home'))

@app.route('/admin/teachers/add')
def admin_add_teacher():
    if 'role' in session and session['role'] == 'Admin':
        return render_template('admin_add_teacher.html')
    return redirect(url_for('home'))

@app.route('/admin/teachers/add', methods=['POST'])
def admin_add_teacher_post():
    if 'role' in session and session['role'] == 'Admin':
        teacher_data = {
            'FullName': request.form['FullName'],
            'Gender': request.form['Gender'],
            'Phone': request.form['Phone'],
            'Email': request.form['Email'],
            'Username': request.form['Username'],
            'Password': request.form['Password']
        }
        teacher_id = user_model.create_teacher(teacher_data)
        if teacher_id:
            return redirect(url_for('admin_teachers'))
        return render_template('admin_add_teacher.html', error='Không tạo được giáo viên. Kiểm tra username hoặc dữ liệu.', teacher=teacher_data,
                               action_url=url_for('admin_add_teacher'), submit_label='💾 Thêm Giáo viên', form_title='Thêm Giáo viên mới')
    return redirect(url_for('home'))

@app.route('/admin/teachers/edit/<teacher_id>', methods=['GET', 'POST'])
def admin_edit_teacher(teacher_id):
    if 'role' in session and session['role'] == 'Admin':
        teacher = user_model.get_teacher_by_id(teacher_id)
        if not teacher:
            return redirect(url_for('admin_teachers'))

        if request.method == 'POST':
            teacher_data = {
                'FullName': request.form['FullName'],
                'Gender': request.form['Gender'],
                'Phone': request.form['Phone'],
                'Email': request.form['Email'],
                'Username': request.form['Username'],
                'Password': request.form.get('Password', '').strip()
            }
            if teacher_data['Password'] == '':
                teacher_data.pop('Password')

            if user_model.update_teacher(teacher_id, teacher_data):
                return redirect(url_for('admin_teachers'))
            return render_template('admin_add_teacher.html', classes=None, teacher=teacher_data,
                                   error='Không cập nhật được giáo viên. Vui lòng thử lại.',
                                   action_url=url_for('admin_edit_teacher', teacher_id=teacher_id),
                                   submit_label='💾 Cập nhật Giáo viên',
                                   form_title='Cập nhật Giáo viên',
                                   teacher_id=teacher_id)

        return render_template('admin_add_teacher.html', teacher=teacher,
                               action_url=url_for('admin_edit_teacher', teacher_id=teacher_id),
                               submit_label='💾 Cập nhật Giáo viên',
                               form_title='Cập nhật Giáo viên',
                               teacher_id=teacher_id)
    return redirect(url_for('home'))

@app.route('/admin/teachers/delete/<teacher_id>', methods=['POST'])
def admin_delete_teacher(teacher_id):
    if 'role' in session and session['role'] == 'Admin':
        user_model.delete_teacher(teacher_id)
        return redirect(url_for('admin_teachers'))
    return redirect(url_for('home'))

@app.route('/admin/categories')
def admin_categories():
    if 'role' in session and session['role'] == 'Admin':
        classes = student_model.get_all_classes()
        subjects = grade_model.get_all_subjects()
        return render_template('admin_categories.html', classes=classes, subjects=subjects)
    return redirect(url_for('home'))

@app.route('/admin/assignments', methods=['GET', 'POST'])
def admin_assignments():
    if 'role' in session and session['role'] == 'Admin':
        classes = student_model.get_all_classes()
        subjects = grade_model.get_all_subjects()
        teachers = user_model.get_all_teachers()

        class_id = request.values.get('class_id')
        if not class_id and classes:
            class_id = classes[0]['ClassID']

        selected_class = next((cls for cls in classes if str(cls['ClassID']) == str(class_id)), classes[0] if classes else None)
        student_count = len(student_model.get_students_by_class(class_id)) if class_id else 0
        message = ''

        if request.method == 'POST':
            class_id = request.form.get('class_id') or class_id
            homeroom_teacher_id = request.form.get('homeroom_teacher_id')
            assignments = {}
            for subject in subjects:
                selected_teacher = request.form.get(f"teacher_{subject['SubjectID']}")
                if selected_teacher:
                    assignments[subject['SubjectID']] = selected_teacher

            if grade_model.save_teaching_assignments(class_id, homeroom_teacher_id, assignments):
                message = 'Lưu phân công giảng dạy thành công.'
            else:
                message = 'Lỗi khi lưu phân công giảng dạy. Vui lòng thử lại.'
            return redirect(url_for('admin_assignments', class_id=class_id, message=message))

        message = request.args.get('message', '')
        assignments = grade_model.get_teaching_assignments_for_class(class_id) if class_id else []
        assignment_map = {item['SubjectID']: item for item in assignments}
        homeroom_teacher_id = next((item['TeacherID'] for item in assignments if item['IsHomeroomTeacher']), None)

        subject_teachers = {}
        for subject in subjects:
            subject_teachers[subject['SubjectID']] = grade_model.get_teachers_by_subject(subject['SubjectID'])

        return render_template(
            'admin_assignments.html',
            classes=classes,
            subjects=subjects,
            teachers=teachers,
            assignments=assignment_map,
            subject_teachers=subject_teachers,
            class_id=class_id,
            class_name=selected_class['ClassName'] if selected_class else None,
            student_count=student_count,
            homeroom_teacher_id=homeroom_teacher_id,
            message=message
        )
    return redirect(url_for('home'))

@app.route('/admin/reports')
def admin_reports():
    if 'role' in session and session['role'] == 'Admin':
        grades = grade_model.get_all_grades()
        return render_template('admin_reports.html', grades=grades)
    return redirect(url_for('home'))

# Routes cho Teacher
@app.route('/teacher/dashboard')
def teacher_dashboard():
    if 'role' in session and session['role'] == 'Teacher':
        teacher = _get_teacher()
        classes = student_model.get_all_classes()
        subjects = grade_model.get_subjects_for_teacher(teacher['TeacherID']) if teacher else []
        notices = grade_model.get_teacher_assignment_notifications(teacher['TeacherID']) if teacher else []
        return render_template('teacher_dashboard_home.html', classes=classes, subjects=subjects, teacher=teacher, notices=notices)
    return redirect(url_for('home'))

@app.route('/teacher/grades')
def teacher_grades():
    if 'role' in session and session['role'] == 'Teacher':
        teacher = _get_teacher()
        if not teacher:
            return redirect(url_for('home'))

        subjects = grade_model.get_subjects_for_teacher(teacher['TeacherID'])
        error = request.args.get('error', '')

        if not subjects:
            return render_template('teacher_grades.html', grades=[], class_id=None, subject_id=None, classes=[], subjects=[], teacher=teacher, error='Bạn chưa được phân công môn học nào.')

        subject_id = request.args.get('subject_id')
        if subject_id is None or not any(str(s['SubjectID']) == str(subject_id) for s in subjects):
            subject_id = subjects[0]['SubjectID']

        classes = grade_model.get_classes_for_teacher_subject(teacher['TeacherID'], subject_id)
        if not classes:
            return render_template('teacher_grades.html', grades=[], class_id=None, subject_id=subject_id, classes=[], subjects=subjects, teacher=teacher, error='Bạn chưa được phân công dạy môn này cho lớp nào.')

        class_id = request.args.get('class_id')
        if class_id is None or not any(str(c['ClassID']) == str(class_id) for c in classes):
            class_id = classes[0]['ClassID']

        grades = grade_model.get_grades_by_class(class_id, subject_id)
        return render_template('teacher_grades.html', 
                             grades=grades, 
                             class_id=class_id, 
                             subject_id=subject_id,
                             classes=classes,
                             subjects=subjects,
                             teacher=teacher,
                             error=error)
    return redirect(url_for('home'))

@app.route('/teacher/save_grades', methods=['POST'])
def save_grades():
    if 'role' in session and session['role'] == 'Teacher':
        teacher = _get_teacher()
        if not teacher:
            return redirect(url_for('home'))

        class_id = request.form.get('class_id')
        subject_id = request.form.get('subject_id')
        if not grade_model.is_teacher_assigned_to_class_subject(teacher['TeacherID'], class_id, subject_id):
            return redirect(url_for('teacher_grades', class_id=class_id, subject_id=subject_id, error='Bạn không được phép nhập điểm cho môn/lớp này.'))

        def parse_score(value):
            if value is None:
                return None
            value = value.strip()
            if value == '':
                return None
            try:
                return float(value)
            except ValueError:
                return None

        # Lặp qua các học sinh để cập nhật điểm
        for key in request.form.keys():
            if key.startswith('score1_'):
                student_id = key.split('_', 1)[1]
                score1 = parse_score(request.form.get(f'score1_{student_id}'))
                score2 = parse_score(request.form.get(f'score2_{student_id}'))
                score3 = parse_score(request.form.get(f'score3_{student_id}'))

                if score1 is None and score2 is None and score3 is None:
                    continue

                scores = {
                    'Score1': score1,
                    'Score2': score2,
                    'Score3': score3
                }
                grade_model.update_grade(student_id, subject_id, scores)

        return redirect(url_for('teacher_grades', class_id=class_id, subject_id=subject_id))
    return redirect(url_for('home'))

@app.route('/teacher/classes')
def teacher_classes():
    if 'role' in session and session['role'] == 'Teacher':
        username = session.get('user')
        teacher = user_model.get_teacher_by_username(username)
        classes = student_model.get_all_classes()
        return render_template('teacher_classes.html', classes=classes, teacher=teacher)
    return redirect(url_for('home'))

@app.route('/teacher/students/<class_id>')
def teacher_students(class_id):
    if 'role' in session and session['role'] == 'Teacher':
        students = student_model.get_students_by_class(class_id)
        print(f"DEBUG: class_id={class_id}, students count={len(students) if students else 0}")
        print(f"DEBUG: students data={students}")
        return render_template('teacher_students.html', class_id=class_id, students=students)
    return redirect(url_for('home'))

@app.route('/teacher/conduct', methods=['GET', 'POST'])
def teacher_conduct():
    if 'role' in session and session['role'] == 'Teacher':
        username = session.get('user')
        teacher = user_model.get_teacher_by_username(username)
        if not teacher:
            return redirect(url_for('home'))

        class_id = conduct_model.get_homeroom_class_for_teacher(teacher['TeacherID'])
        if not class_id:
            return render_template(
                'teacher_conduct.html',
                students=[],
                teacher=teacher,
                error='Bạn không phải giáo viên chủ nhiệm của lớp nào.',
                semesters=conduct_model.get_all_semesters(),
                years=conduct_model.get_all_school_years(),
                semester_id=1,
                year_id=conduct_model.get_current_school_year(),
                class_name=None
            )

        semester_id = request.values.get('semester_id', 1)
        year_id = request.values.get('year_id', conduct_model.get_current_school_year())
        try:
            semester_id = int(semester_id)
        except ValueError:
            semester_id = 1

        if request.method == 'POST':
            student_ids = request.form.getlist('student_id')
            for student_id in student_ids:
                conduct_type = request.form.get(f'conduct_{student_id}')
                teacher_remarks = request.form.get(f'remark_{student_id}', '').strip()
                if conduct_type:
                    conduct_model.save_conduct(student_id, semester_id, year_id, conduct_type, teacher_remarks)
            return redirect(url_for('teacher_conduct', semester_id=semester_id, year_id=year_id))

        students = conduct_model.get_students_with_conduct(class_id, semester_id, year_id)
        years = conduct_model.get_all_school_years()
        semesters = conduct_model.get_all_semesters()
        class_name = students[0]['ClassName'] if students else class_id
        return render_template(
            'teacher_conduct.html',
            students=students,
            teacher=teacher,
            semesters=semesters,
            years=years,
            semester_id=semester_id,
            year_id=year_id,
            class_id=class_id,
            class_name=class_name
        )
    return redirect(url_for('home'))

# Routes cho Student
@app.route('/student/dashboard')
def student_dashboard():
    if 'role' in session and session['role'] == 'Student':
        username = session.get('user')
        student = student_model.get_student_by_username(username)
        if not student:
            return redirect(url_for('home'))

        grades = grade_model.get_grades_by_student(student['StudentID'])
        average_score = grade_model.compute_student_average(grades)
        academic_rank = grade_model.get_academic_rank(average_score)
        conduct = conduct_model.get_latest_conduct(student['StudentID'])
        return render_template(
            'student_dashboard.html',
            grades=grades,
            student=student,
            conduct=conduct,
            average_score=average_score,
            academic_rank=academic_rank
        )
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)