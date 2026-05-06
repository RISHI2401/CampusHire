from flask import Blueprint, request, redirect, url_for, session, flash, render_template
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin': return redirect(url_for('admin.admin_dashboard'))
        elif role == 'company': return redirect(url_for('company.company_dashboard'))
        elif role == 'student': return redirect(url_for('student.student_dashboard'))
    return render_template('index.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle new user registration and insert necessary profile rows."""
    if request.method == 'GET':
        return render_template('register.html')
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        status = 'active' if role == 'student' else 'pending'
        hashed_password = generate_password_hash(password)
        
        conn = db.get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role, status) VALUES (?, ?, ?, ?)",
                (username, hashed_password, role, status)
            )
            user_id = cursor.lastrowid
            
            # Create corresponding sub-profiles to satisfy schema foreign keys
            if role == 'company':
                cursor.execute("INSERT INTO companies (user_id, company_name) VALUES (?, ?)", (user_id, username))
            elif role == 'student':
                cursor.execute("INSERT INTO students (user_id, cgpa, branch, contact, resume) VALUES (?, ?, ?, '', '')", (user_id, 0.0, "N/A"))
                
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('auth.login'))
            
        except sqlite3.IntegrityError:
            flash("Username already taken! Please choose another.", "error")
            return redirect(url_for('auth.register'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login logic and setup context."""
    if request.method == 'GET':
        return render_template('login.html')
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = db.get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user_row = cursor.fetchone() 
        
        if user_row is None or not check_password_hash(dict(user_row)['password'], password):
            flash("Invalid username or password.", "error")
            return redirect(url_for('auth.login'))
            
        user = dict(user_row)
        
        if user['status'] == 'blacklisted':
            flash("Your account has been securely deactivated by an administrator.", "error")
            return redirect(url_for('auth.login'))
            
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['status'] = user['status']
        
        # Extrapolate specialized foreign key identifiers into the session for simpler queries down the line
        if user['role'] == 'company':
            cursor.execute("SELECT id FROM companies WHERE user_id = ?", (user['id'],))
            comp_row = cursor.fetchone()
            if comp_row: session['company_id'] = dict(comp_row)['id']
        elif user['role'] == 'student':
            cursor.execute("SELECT id FROM students WHERE user_id = ?", (user['id'],))
            stud_row = cursor.fetchone()
            if stud_row: session['student_id'] = dict(stud_row)['id']
        
        return redirect(url_for(f"{user['role']}.{user['role']}_dashboard"))

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have safely logged out.", "success")
    return redirect(url_for('auth.login'))
