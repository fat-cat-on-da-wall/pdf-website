import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
import os

class FreshAuthDB:
    def __init__(self, db_path='pdf_compressor.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Read and execute the schema
        with open('backend/schema.sql', 'r') as schema_file:
            schema = schema_file.read()
            # Split by semicolons and execute each statement
            statements = schema.split(';')
            for statement in statements:
                statement = statement.strip()
                if statement:
                    try:
                        cursor.execute(statement)
                    except sqlite3.OperationalError as e:
                        # Ignore errors if table already exists
                        if 'already exists' not in str(e):
                            print(f"Error executing statement: {e}")
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash a password with a salt"""
        salt = secrets.token_hex(16)
        pwdhash = hashlib.pbkdf2_hmac('sha256', 
                                      password.encode('utf-8'), 
                                      salt.encode('utf-8'), 
                                      100000)
        return salt + pwdhash.hex()
    
    def verify_password(self, password, stored_hash):
        """Verify a password against its hash"""
        salt = stored_hash[:32]  # First 32 chars are the salt
        stored_pwd = stored_hash[32:]
        
        pwdhash = hashlib.pbkdf2_hmac('sha256',
                                      password.encode('utf-8'),
                                      salt.encode('utf-8'),
                                      100000)
        return pwdhash.hex() == stored_pwd
    
    def create_user(self, username, email, password):
        """Create a new user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            hashed_password = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, hashed_password))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return user_id
        except sqlite3.IntegrityError as e:
            conn.close()
            if 'username' in str(e) or 'UNIQUE constraint failed: users.username' in str(e):
                raise ValueError("Username already exists")
            elif 'email' in str(e) or 'UNIQUE constraint failed: users.email' in str(e):
                raise ValueError("Email already exists")
            else:
                raise e
    
    def authenticate_user(self, username, password):
        """Authenticate a user and return user info if successful"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, password_hash
            FROM users
            WHERE username = ? OR email = ?
        ''', (username, username))
        
        user = cursor.fetchone()
        conn.close()
        
        if user and self.verify_password(password, user[3]):
            return {'id': user[0], 'username': user[1], 'email': user[2]}
        return None
    
    def create_session(self, user_id):
        """Create a new session for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(days=7)  # 7 days expiry
        
        cursor.execute('''
            INSERT INTO user_sessions (user_id, session_token, expires_at)
            VALUES (?, ?, ?)
        ''', (user_id, session_token, expires_at))
        
        conn.commit()
        conn.close()
        return session_token
    
    def validate_session(self, session_token):
        """Validate a session token and return user info if valid"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.user_id, u.username, u.email
            FROM user_sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.session_token = ? AND s.expires_at > ?
        ''', (session_token, datetime.now()))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {'id': result[0], 'username': result[1], 'email': result[2]}
        return None
    
    def delete_session(self, session_token):
        """Delete a session (logout)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM user_sessions WHERE session_token = ?', (session_token,))
        conn.commit()
        conn.close()
    
    def save_pdf_file(self, user_id, original_filename, stored_filename, original_size, compression_level):
        """Save information about an uploaded PDF file"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO pdf_files (user_id, original_filename, stored_filename, original_size, compression_level)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, original_filename, stored_filename, original_size, compression_level))
        
        file_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return file_id
    
    def get_user_files(self, user_id):
        """Get all PDF files for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT original_filename, stored_filename, original_size, compressed_size, compression_level, upload_date
            FROM pdf_files
            WHERE user_id = ?
            ORDER BY upload_date DESC
        ''', (user_id,))
        
        files = cursor.fetchall()
        conn.close()
        return files