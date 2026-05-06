from flask import Blueprint, session, render_template, redirect, url_for, flash, request
import sqlite3
import db
from helpers import check_role

student_bp = Blueprint('student', __name__)

@student_bp.route('/student')
def student_dashboard():
    """Dashboard showing all drives student applied to, alongside new open drives."""
    if not check_role('student'): return redirect(url_for('auth.login'))
         
    conn = db.get_db()
    cursor = conn.cursor()
    student_id = session.get('student_id')
    
    # View 1: History of Applications
    cursor.execute("""
        SELECT drives.title, companies.company_name, applications.status 
        FROM applications 
        JOIN drives ON applications.drive_id = drives.id
        JOIN companies ON drives.company_id = companies.id
        WHERE applications.student_id = ?
    """, (student_id,))
    my_applications = [dict(row) for row in cursor.fetchall()]
    
    # View 2: Drives available to apply to (approved, but not yet applied)
    cursor.execute("""
        SELECT drives.id, drives.title, drives.description, companies.company_name 
        FROM drives 
        JOIN companies ON drives.company_id = companies.id 
        WHERE drives.status = 'approved' 
        AND drives.id NOT IN (
            SELECT drive_id FROM applications WHERE student_id = ?
        )
    """, (student_id,))
    available_drives = [dict(row) for row in cursor.fetchall()]
    
    return render_template('student_dashboard.html', 
                            applications=my_applications, 
                            drives=available_drives)

@student_bp.route('/student/apply/<int:drive_id>', methods=['POST'])
def apply_drive(drive_id):
    """Students insert application to open drive."""
    if not check_role('student'): return redirect(url_for('auth.login'))
         
    student_id = session.get('student_id')
    conn = db.get_db()
    
    try:
        conn.execute("INSERT INTO applications (student_id, drive_id, status) VALUES (?, ?, 'applied')", 
                    (student_id, drive_id))
        conn.commit()
        flash("Successfully applied to the drive!", "success")
    except sqlite3.IntegrityError:
        # Schema constraint UNIQUE(student_id, drive_id) prevents duplication
        flash("You have already applied to this drive.", "error")
        
    return redirect(url_for('student.student_dashboard'))

import os
from werkzeug.utils import secure_filename
from flask import current_app

@student_bp.route('/student/profile', methods=['GET', 'POST'])
def profile():
    """Allows student to update basic profile information and upload a resume."""
    if not check_role('student'): return redirect(url_for('auth.login'))
    
    conn = db.get_db()
    if request.method == 'POST':
        cgpa = request.form.get('cgpa')
        branch = request.form.get('branch')
        contact = request.form.get('contact')
        
        resume_file = request.files.get('resume')
        resume_filename = ""
        
        if resume_file and resume_file.filename != '':
            resume_filename = secure_filename(resume_file.filename)
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            resume_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], resume_filename))
            
            conn.execute("UPDATE students SET cgpa = ?, branch = ?, contact = ?, resume = ? WHERE user_id = ?", 
                        (cgpa, branch, contact, resume_filename, session['user_id']))
        else:
            conn.execute("UPDATE students SET cgpa = ?, branch = ?, contact = ? WHERE user_id = ?", 
                        (cgpa, branch, contact, session['user_id']))
                        
        conn.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for('student.student_dashboard'))
        
    student_row = conn.execute("SELECT * FROM students WHERE user_id = ?", (session['user_id'],)).fetchone()
    return render_template('student_profile.html', student=dict(student_row))
