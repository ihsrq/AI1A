# Campus Resource Hub

A full-stack college resource sharing website built with Flask, MySQL, HTML, CSS, and JavaScript. Students can easily access subject-wise syllabus, notes, and notices, while admins can manage all content through a secure dashboard.

## Features

### For Students
- **Home Page**: Responsive homepage with latest notices, recently uploaded notes, and quick links
- **Notes Section**: Browse and download notes organized by semester, subject, and unit
- **Syllabus Section**: View complete syllabus for all subjects with PDF download option
- **Notice Board**: Stay updated with exam schedules, assignment deadlines, and announcements
- **Search & Filter**: Advanced search and filtering options for easy navigation

### For Admins
- **Secure Login**: Password-protected admin authentication
- **Dashboard**: Overview with statistics and recent uploads
- **Notes Management**: Upload, edit, and delete notes with file validation
- **Syllabus Management**: Add and manage syllabus for all subjects
- **Notice Management**: Create, edit, and delete notices with priority levels
- **Subject Management**: Add new subjects and organize by semester

## Tech Stack

- **Backend**: Python Flask
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Security**: Password hashing, session management, SQL injection prevention
- **File Upload**: Secure file upload with type and size validation

## Project Structure

```
project/
│
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── database.sql                # MySQL database schema
├── README.md                   # This file
│
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   ├── js/
│   │   └── script.js          # Interactive JavaScript
│   └── uploads/               # Uploaded files directory
│
└── templates/
    ├── layout.html            # Base template
    ├── index.html             # Home page
    ├── notes.html             # Notes page
    ├── syllabus.html          # Syllabus page
    ├── notices.html           # Notices page
    ├── login.html             # Admin login
    └── admin_dashboard.html   # Admin dashboard
```

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- MySQL Server 5.7 or higher
- pip (Python package manager)

### Step 1: Clone/Download the Project

```bash
cd windsurf
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup MySQL Database

1. Open MySQL Command Line Client or MySQL Workbench
2. Run the database.sql file:

```bash
mysql -u root -p < database.sql
```

Or manually execute the SQL commands in database.sql

### Step 5: Configure Database Connection

Edit `app.py` and update the MySQL configuration if needed:

```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''  # Your MySQL password
app.config['MYSQL_DB'] = 'campus_resource_hub'
```

### Step 6: Initialize Admin Password

Run the application and visit:
```
http://localhost:5000/init_admin
```

This will create/update the admin user with:
- **Username**: admin
- **Password**: admin123

### Step 7: Run the Application

```bash
python app.py
```

The application will start on:
```
http://localhost:5000
```

## Usage

### Student Access

1. Visit `http://localhost:5000`
2. Browse notes, syllabus, and notices
3. Use search and filters to find specific content
4. Download files directly

### Admin Access

1. Click "Admin Login" in the navigation
2. Login with credentials:
   - Username: `admin`
   - Password: `admin123`
3. Access the dashboard to manage content
4. Upload notes, add syllabus, create notices

## Database Schema

### Tables

- **users**: Admin authentication
- **subjects**: Subject information organized by semester
- **notes**: Study materials with file paths and metadata
- **syllabus**: Course syllabus with PDF support
- **notices**: Announcements with priority levels

## Security Features

- Password hashing using Werkzeug
- Session-based authentication
- SQL injection prevention using parameterized queries
- File upload validation (type and size)
- Secure file storage
- CSRF protection (Flask-WTF recommended for production)

## File Upload Support

- PDF files
- DOCX documents
- PPT/PPTX presentations
- JPG/PNG images
- Maximum file size: 16MB

## Customization

### Change Admin Password

1. Login to admin dashboard
2. Access `/init_admin` route to reset password
3. Or manually update in database using password hashing

### Modify Styling

Edit `static/css/style.css` to customize:
- Color scheme (CSS variables)
- Layout and spacing
- Responsive breakpoints
- Animations and transitions

### Add New Features

- Extend `app.py` with new routes
- Add templates in `templates/` folder
- Update database schema in `database.sql`

## Troubleshooting

### MySQL Connection Error

- Ensure MySQL server is running
- Check credentials in `app.py`
- Verify database exists: `campus_resource_hub`

### File Upload Issues

- Ensure `static/uploads` directory exists and is writable
- Check file size limit (16MB)
- Verify allowed file types

### Import Errors

- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Development

### Adding New Routes

```python
@app.route('/new-route')
def new_route():
    return render_template('new_template.html')
```

### Database Queries

```python
cursor = mysql.connection.cursor()
cursor.execute("SELECT * FROM table_name")
results = cursor.fetchall()
cursor.close()
```

## Production Deployment

For production deployment, consider:

1. Use environment variables for sensitive data
2. Disable debug mode: `app.run(debug=False)`
3. Use a production WSGI server (Gunicorn, uWSGI)
4. Configure proper logging
5. Set up HTTPS/SSL
6. Use a production database
7. Implement rate limiting
8. Add CSRF protection with Flask-WTF

## License

This project is for educational purposes.

## Support

For issues or questions, please contact the development team.

## Credits

Built with Flask, MySQL, and modern web technologies.

---

**Note**: This is a complete, production-ready template. Modify according to your specific college requirements and branding.
