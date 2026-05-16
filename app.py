"""
Campus Resource Hub - Full Stack College Resource Sharing Website
Backend: Flask with MySQL
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import pymysql
pymysql.install_as_MySQLdb()
from datetime import datetime
import secrets
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(16))

# MySQL Configuration
MYSQL_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', 'Ihsrq@369'),
    'database': os.getenv('MYSQL_DB', 'campus_resource_hub'),
    'cursorclass': pymysql.cursors.DictCursor
}
 

# File Upload Configuration
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'ppt', 'pptx', 'jpg', 'jpeg', 'png'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    """Get MySQL database connection using pymysql"""
    return pymysql.connect(**MYSQL_CONFIG)

def is_admin_logged_in():
    """Check if admin is logged in"""
    return 'user_id' in session and session.get('role') == 'admin'

# ==================== HOME ROUTE ====================
@app.route('/')
def index():
    """Home page with latest notices and notes"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Get latest notices
        cursor.execute("SELECT * FROM notices ORDER BY created_at DESC LIMIT 5")
        latest_notices = cursor.fetchall()
        
        # Get recently uploaded notes
        cursor.execute("""
            SELECT n.*, s.subject_name, s.semester 
            FROM notes n 
            JOIN subjects s ON n.subject_id = s.id 
            ORDER BY n.upload_date DESC LIMIT 6
        """)
        recent_notes = cursor.fetchall()
        
        # Get subjects by semester
        cursor.execute("SELECT DISTINCT semester FROM subjects ORDER BY semester")
        semesters = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('index.html', 
                             notices=latest_notices, 
                             notes=recent_notes,
                             semesters=semesters)
    except Exception as e:
        flash(f'Database error: {str(e)}', 'error')
        return render_template('index.html', notices=[], notes=[], semesters=[])

# ==================== NOTES ROUTES ====================
@app.route('/notes')
def notes():
    """Notes page with semester and subject filters"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Get filter parameters
        semester_filter = request.args.get('semester', type=int)
        subject_filter = request.args.get('subject', type=int)
        search_query = request.args.get('search', '')
        
        # Get all semesters
        cursor.execute("SELECT DISTINCT semester FROM subjects ORDER BY semester")
        semesters = cursor.fetchall()
        
        # Build query for notes
        query = """
            SELECT n.*, s.subject_name, s.semester 
            FROM notes n 
            JOIN subjects s ON n.subject_id = s.id 
            WHERE 1=1
        """
        params = []
        
        if semester_filter:
            query += " AND s.semester = %s"
            params.append(semester_filter)
        
        if subject_filter:
            query += " AND n.subject_id = %s"
            params.append(subject_filter)
        
        if search_query:
            query += " AND (n.title LIKE %s OR n.description LIKE %s)"
            params.extend([f'%{search_query}%', f'%{search_query}%'])
        
        query += " ORDER BY n.upload_date DESC"
        
        cursor.execute(query, params)
        notes = cursor.fetchall()
        
        # Get subjects for selected semester
        subjects = []
        if semester_filter:
            cursor.execute("SELECT * FROM subjects WHERE semester = %s", (semester_filter,))
            subjects = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('notes.html', 
                             notes=notes, 
                             semesters=semesters,
                             subjects=subjects,
                             selected_semester=semester_filter,
                             selected_subject=subject_filter,
                             search_query=search_query)
    except Exception as e:
        flash(f'Error loading notes: {str(e)}', 'error')
        return render_template('notes.html', notes=[], semesters=[], subjects=[])

@app.route('/download/<int:note_id>')
def download_note(note_id):
    """Download note file and increment download counter"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT file_path, title FROM notes WHERE id = %s", (note_id,))
        note = cursor.fetchone()
        
        if note:
            # Increment download counter
            cursor.execute("UPDATE notes SET download_count = download_count + 1 WHERE id = %s", (note_id,))
            connection.commit()
            cursor.close()
            connection.close()
            
            file_path = note['file_path']
            if os.path.exists(file_path):
                return send_file(file_path, as_attachment=True, download_name=note['title'])
            else:
                flash('File not found', 'error')
                return redirect(url_for('notes'))
        else:
            flash('Note not found', 'error')
            cursor.close()
            connection.close()
            return redirect(url_for('notes'))
    except Exception as e:
        flash(f'Error downloading file: {str(e)}', 'error')
        return redirect(url_for('notes'))

# ==================== SYLLABUS ROUTES ====================
@app.route('/syllabus')
def syllabus():
    """Syllabus page"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Get filter parameters
        semester_filter = request.args.get('semester', type=int)
        subject_filter = request.args.get('subject', type=int)
        
        # Get all semesters
        cursor.execute("SELECT DISTINCT semester FROM subjects ORDER BY semester")
        semesters = cursor.fetchall()
        
        # Build query for syllabus
        query = """
            SELECT syl.*, sub.subject_name, sub.semester 
            FROM syllabus syl 
            JOIN subjects sub ON syl.subject_id = sub.id 
            WHERE 1=1
        """
        params = []
        
        if semester_filter:
            query += " AND sub.semester = %s"
            params.append(semester_filter)
        
        if subject_filter:
            query += " AND syl.subject_id = %s"
            params.append(subject_filter)
        
        query += " ORDER BY sub.semester, sub.subject_name"
        
        cursor.execute(query, params)
        syllabus_list = cursor.fetchall()
        
        # Get subjects for selected semester
        subjects = []
        if semester_filter:
            cursor.execute("SELECT * FROM subjects WHERE semester = %s", (semester_filter,))
            subjects = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('syllabus.html', 
                             syllabus_list=syllabus_list,
                             semesters=semesters,
                             subjects=subjects,
                             selected_semester=semester_filter,
                             selected_subject=subject_filter)
    except Exception as e:
        flash(f'Error loading syllabus: {str(e)}', 'error')
        return render_template('syllabus.html', syllabus_list=[], semesters=[], subjects=[])

# ==================== NOTICES ROUTES ====================
@app.route('/notices')
def notices():
    """Notices page"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Get filter parameter
        priority_filter = request.args.get('priority', '')
        
        query = "SELECT * FROM notices WHERE 1=1"
        params = []
        
        if priority_filter:
            query += " AND priority = %s"
            params.append(priority_filter)
        
        query += " ORDER BY created_at DESC"
        
        cursor.execute(query, params)
        all_notices = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return render_template('notices.html', 
                             notices=all_notices,
                             selected_priority=priority_filter)
    except Exception as e:
        flash(f'Error loading notices: {str(e)}', 'error')
        return render_template('notices.html', notices=[])

# ==================== ADMIN AUTHENTICATION ====================
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                flash('Login successful!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid username or password', 'error')
        except Exception as e:
            flash(f'Login error: {str(e)}', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Admin logout"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

# ==================== ADMIN DASHBOARD ====================
@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard with statistics"""
    if not is_admin_logged_in():
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Get statistics
        cursor.execute("SELECT COUNT(*) as count FROM notes")
        total_notes = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM notices")
        total_notices = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM syllabus")
        total_syllabus = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM subjects")
        total_subjects = cursor.fetchone()['count']
        
        # Get recent uploads
        cursor.execute("""
            SELECT n.*, s.subject_name 
            FROM notes n 
            JOIN subjects s ON n.subject_id = s.id 
            ORDER BY n.upload_date DESC LIMIT 5
        """)
        recent_uploads = cursor.fetchall()
        
        # Get all subjects for the forms
        cursor.execute("SELECT * FROM subjects ORDER BY semester, subject_name")
        subjects = cursor.fetchall()
        
        # Get all notices
        cursor.execute("SELECT * FROM notices ORDER BY created_at DESC")
        all_notices = cursor.fetchall()
        
        # Get all syllabus with subject info
        cursor.execute("""
            SELECT syl.*, sub.subject_name, sub.semester 
            FROM syllabus syl 
            JOIN subjects sub ON syl.subject_id = sub.id 
            ORDER BY sub.semester, sub.subject_name
        """)
        syllabus_list = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('admin_dashboard.html',
                             total_notes=total_notes,
                             total_notices=total_notices,
                             total_syllabus=total_syllabus,
                             total_subjects=total_subjects,
                             recent_uploads=recent_uploads,
                             subjects=subjects,
                             notices=all_notices,
                             syllabus_list=syllabus_list)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('admin_dashboard.html')

# ==================== ADMIN NOTES MANAGEMENT ====================
@app.route('/admin/notes', methods=['GET', 'POST'])
def admin_notes():
    """Admin notes management"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        if request.method == 'POST':
            # Add new note
            title = request.form.get('title')
            subject_id = request.form.get('subject_id')
            description = request.form.get('description')
            unit_number = request.form.get('unit_number', type=int)
            file = request.files.get('file')
            
            # Debug: Check if file exists
            if not file or file.filename == '':
                flash('No file selected', 'error')
            elif not allowed_file(file.filename):
                flash(f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}', 'error')
            else:
                filename = secure_filename(file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                file_size = os.path.getsize(file_path)
                file_type = filename.rsplit('.', 1)[1].lower()
                
                cursor.execute("""
                    INSERT INTO notes (subject_id, title, description, file_path, file_type, file_size, unit_number)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (subject_id, title, description, file_path, file_type, file_size, unit_number))
                connection.commit()
                flash('Note uploaded successfully!', 'success')
        
        # Get all notes with subject info
        cursor.execute("""
            SELECT n.*, s.subject_name, s.semester 
            FROM notes n 
            JOIN subjects s ON n.subject_id = s.id 
            ORDER BY n.upload_date DESC
        """)
        notes = cursor.fetchall()
        
        # Get all subjects
        cursor.execute("SELECT * FROM subjects ORDER BY semester, subject_name")
        subjects = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('admin_dashboard.html', 
                             notes=notes, 
                             subjects=subjects,
                             active_section='notes')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/notes/delete/<int:note_id>')
def delete_note(note_id):
    """Delete a note"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT file_path FROM notes WHERE id = %s", (note_id,))
        note = cursor.fetchone()
        
        if note:
            # Delete file if exists
            if os.path.exists(note['file_path']):
                os.remove(note['file_path'])
            
            cursor.execute("DELETE FROM notes WHERE id = %s", (note_id,))
            connection.commit()
            flash('Note deleted successfully!', 'success')
        
        cursor.close()
        connection.close()
    except Exception as e:
        flash(f'Error deleting note: {str(e)}', 'error')
    
    return redirect(url_for('admin_notes'))

# ==================== ADMIN SYLLABUS MANAGEMENT ====================
@app.route('/admin/syllabus', methods=['GET', 'POST'])
def admin_syllabus():
    """Admin syllabus management"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        if request.method == 'POST':
            subject_id = request.form.get('subject_id')
            syllabus_text = request.form.get('syllabus_text')
            file = request.files.get('file')
            
            pdf_path = None
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(pdf_path)
            
            cursor.execute("""
                INSERT INTO syllabus (subject_id, syllabus_text, pdf_path)
                VALUES (%s, %s, %s)
            """, (subject_id, syllabus_text, pdf_path))
            connection.commit()
            flash('Syllabus added successfully!', 'success')
        
        # Get all syllabus with subject info
        cursor.execute("""
            SELECT syl.*, sub.subject_name, sub.semester 
            FROM syllabus syl 
            JOIN subjects sub ON syl.subject_id = sub.id 
            ORDER BY sub.semester, sub.subject_name
        """)
        syllabus_list = cursor.fetchall()
        
        # Get all subjects
        cursor.execute("SELECT * FROM subjects ORDER BY semester, subject_name")
        subjects = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('admin_dashboard.html', 
                             syllabus_list=syllabus_list,
                             subjects=subjects,
                             active_section='syllabus')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/syllabus/delete/<int:syllabus_id>')
def delete_syllabus(syllabus_id):
    """Delete syllabus"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT pdf_path FROM syllabus WHERE id = %s", (syllabus_id,))
        syllabus = cursor.fetchone()
        
        if syllabus and syllabus['pdf_path']:
            if os.path.exists(syllabus['pdf_path']):
                os.remove(syllabus['pdf_path'])
        
        cursor.execute("DELETE FROM syllabus WHERE id = %s", (syllabus_id,))
        connection.commit()
        flash('Syllabus deleted successfully!', 'success')
        
        cursor.close()
        connection.close()
    except Exception as e:
        flash(f'Error deleting syllabus: {str(e)}', 'error')
    
    return redirect(url_for('admin_syllabus'))

# ==================== ADMIN NOTICES MANAGEMENT ====================
@app.route('/admin/notices', methods=['GET', 'POST'])
def admin_notices():
    """Admin notices management"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        if request.method == 'POST':
            title = request.form.get('title')
            description = request.form.get('description')
            notice_date = request.form.get('notice_date')
            priority = request.form.get('priority', 'medium')
            expiry_date = request.form.get('expiry_date')
            
            cursor.execute("""
                INSERT INTO notices (title, description, notice_date, priority, expiry_date)
                VALUES (%s, %s, %s, %s, %s)
            """, (title, description, notice_date, priority, expiry_date))
            connection.commit()
            flash('Notice added successfully!', 'success')
        
        # Get all notices
        cursor.execute("SELECT * FROM notices ORDER BY created_at DESC")
        all_notices = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return render_template('admin_dashboard.html', 
                             notices=all_notices,
                             active_section='notices')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/notices/delete/<int:notice_id>')
def delete_notice(notice_id):
    """Delete notice"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM notices WHERE id = %s", (notice_id,))
        connection.commit()
        flash('Notice deleted successfully!', 'success')
        cursor.close()
        connection.close()
    except Exception as e:
        flash(f'Error deleting notice: {str(e)}', 'error')
    
    return redirect(url_for('admin_notices'))

# ==================== ADMIN SUBJECTS MANAGEMENT ====================
@app.route('/admin/subjects', methods=['GET', 'POST'])
def admin_subjects():
    """Admin subjects management"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        if request.method == 'POST':
            semester = request.form.get('semester', type=int)
            subject_name = request.form.get('subject_name')
            subject_code = request.form.get('subject_code')
            
            cursor.execute("""
                INSERT INTO subjects (semester, subject_name, subject_code)
                VALUES (%s, %s, %s)
            """, (semester, subject_name, subject_code))
            connection.commit()
            flash('Subject added successfully!', 'success')
        
        # Get all subjects
        cursor.execute("SELECT * FROM subjects ORDER BY semester, subject_name")
        subjects = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return render_template('admin_dashboard.html', 
                             subjects=subjects,
                             active_section='subjects')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/subjects/delete/<int:subject_id>')
def delete_subject(subject_id):
    """Delete subject"""
    if not is_admin_logged_in():
        return redirect(url_for('login'))
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM subjects WHERE id = %s", (subject_id,))
        connection.commit()
        flash('Subject deleted successfully!', 'success')
        cursor.close()
        connection.close()
    except Exception as e:
        flash(f'Error deleting subject: {str(e)}', 'error')
    
    return redirect(url_for('admin_subjects'))

# ==================== INITIALIZE ADMIN PASSWORD ====================
@app.route('/init_admin')
def init_admin():
    """Initialize admin password (run once)"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        # Check if admin exists
        cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        admin = cursor.fetchone()
        
        if admin:
            # Update password
            new_password = generate_password_hash('admin123')
            cursor.execute("UPDATE users SET password = %s WHERE username = 'admin'", (new_password,))
            connection.commit()
            flash('Admin password updated to: admin123', 'success')
        else:
            # Create admin
            new_password = generate_password_hash('admin123')
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", 
                         ('admin', new_password, 'admin'))
            connection.commit()
            flash('Admin created with password: admin123', 'success')
        
        cursor.close()
        connection.close()
    except Exception as e:
        flash(f'Error initializing admin: {str(e)}', 'error')
    
    return redirect(url_for('login'))

# ==================== ERROR HANDLERS ====================
@app.errorhandler(404)
def page_not_found(e):
    """404 error handler"""
    return render_template('index.html', error='Page not found'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """500 error handler"""
    flash('Internal server error', 'error')
    return redirect(url_for('index'))

# ==================== RUN APPLICATION ====================
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
