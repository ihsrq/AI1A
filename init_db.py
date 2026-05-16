"""
Initialize database with sample data
"""
import pymysql

# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Ihsrq@369',
    'database': 'campus_resource_hub',
    'cursorclass': pymysql.cursors.DictCursor
}

try:
    # Read the SQL file
    with open('database.sql', 'r') as f:
        sql_content = f.read()
    
    # Split by semicolon to execute individual statements
    statements = sql_content.split(';')
    
    # Connect to database
    connection = pymysql.connect(**MYSQL_CONFIG)
    cursor = connection.cursor()
    
    # Execute each statement
    for statement in statements:
        statement = statement.strip()
        if statement and not statement.startswith('--'):
            cursor.execute(statement)
    
    connection.commit()
    cursor.close()
    connection.close()
    
    print("Database initialized successfully!")
except Exception as e:
    print(f"Error: {e}")
