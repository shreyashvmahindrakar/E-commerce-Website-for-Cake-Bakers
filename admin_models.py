"""
Admin authentication and user management
"""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from models import DB_PATH, get_db_connection

def init_admin_database():
    """Initialize admin users table."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create default admin if not exists
    cursor.execute('SELECT COUNT(*) FROM admin_users WHERE username = ?', ('admin',))
    if cursor.fetchone()[0] == 0:
        default_password = generate_password_hash('admin123')
        cursor.execute('''
            INSERT INTO admin_users (username, email, password_hash)
            VALUES (?, ?, ?)
        ''', ('admin', 'admin@maveefoods.com', default_password))
        print("Default admin created: username='admin', password='admin123'")
    
    conn.commit()
    conn.close()


def get_admin_by_username(username):
    """Get admin user by username."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM admin_users WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def verify_admin_password(username, password):
    """Verify admin password."""
    admin = get_admin_by_username(username)
    if admin and check_password_hash(admin['password_hash'], password):
        return admin
    return None


def create_admin_user(username, email, password):
    """Create a new admin user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    password_hash = generate_password_hash(password)
    try:
        cursor.execute('''
            INSERT INTO admin_users (username, email, password_hash)
            VALUES (?, ?, ?)
        ''', (username, email, password_hash))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


