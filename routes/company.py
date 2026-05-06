from flask import Blueprint, session, render_template, redirect, url_for, request, flash
import db
from helpers import check_role

company_bp = Blueprint('company', __name__)

@company_bp.route('/company')
def company_dashboard():
    if not check_role('company'): return redirect(url_for('auth.login'))
        
    conn = db.get_db()
    
    user_row = conn.execute("SELECT status FROM users WHERE id = ?", (session.get('user_id'),)).fetchone()
    if not user_row or user_row['status'] != 'active':
        return render_template('company_pending.html')
        
    # Use LEFT JOIN to count applications per drive
    drives = conn.execute("""
        SELECT drives.*, COUNT(applications.id) as app_count 
        FROM drives 
        LEFT JOIN applications ON drives.id = applications.drive_id 
        WHERE drives.company_id = ?
        GROUP BY drives.id
    """, (session.get('company_id'),)).fetchall()
    
    return render_template('company_dashboard.html', drives=[dict(d) for d in drives])

@company_bp.route('/company/profile', methods=['GET', 'POST'])
def profile():
    if not check_role('company'): return redirect(url_for('auth.login'))
    
    conn = db.get_db()
    if request.method == 'POST':
        cname = request.form.get('company_name')
        conn.execute("UPDATE companies SET company_name = ? WHERE id = ?", (cname, session['company_id']))
        conn.commit()
        flash("Company details updated successfully.", "success")
        return redirect(url_for('company.company_dashboard'))
        
    c_row = conn.execute("SELECT * FROM companies WHERE id = ?", (session['company_id'],)).fetchone()
    return render_template('company_profile.html', company=dict(c_row))

@company_bp.route('/company/drive/new', methods=['GET', 'POST'])
def create_drive():
    if not check_role('company'): return redirect(url_for('auth.login'))
        
    conn = db.get_db()
    user_row = conn.execute("SELECT status FROM users WHERE id = ?", (session.get('user_id'),)).fetchone()
    if not user_row or user_row['status'] != 'active':
        flash("Your account is pending or frozen. Action forbidden.", "error")
        return redirect(url_for('company.company_dashboard'))
        
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        company_id = session.get('company_id')
        
        conn.execute("INSERT INTO drives (company_id, title, description, status) VALUES (?, ?, ?, 'pending')",
                    (company_id, title, description))
        conn.commit()
        
        flash("Job drive created successfully. Waiting for admin approval.", "success")
        return redirect(url_for('company.company_dashboard'))
        
    return render_template('create_drive.html')

@company_bp.route('/company/drive/edit/<int:drive_id>', methods=['GET', 'POST'])
def edit_drive(drive_id):
    if not check_role('company'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        conn.execute("UPDATE drives SET title=?, description=? WHERE id=? AND company_id=?", 
                     (title, description, drive_id, session['company_id']))
        conn.commit()
        flash("Drive updated.", "success")
        return redirect(url_for('company.company_dashboard'))
        
    drive = conn.execute("SELECT * FROM drives WHERE id=? AND company_id=?", (drive_id, session['company_id'])).fetchone()
    if not drive: return redirect(url_for('company.company_dashboard'))
    return render_template('edit_drive.html', drive=dict(drive))

@company_bp.route('/company/drive/close/<int:drive_id>', methods=['POST'])
def close_drive(drive_id):
    if not check_role('company'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("UPDATE drives SET status='closed' WHERE id=? AND company_id=?", (drive_id, session['company_id']))
    conn.commit()
    flash("Drive closed manually.", "info")
    return redirect(url_for('company.company_dashboard'))

@company_bp.route('/company/drive/delete/<int:drive_id>', methods=['POST'])
def delete_drive(drive_id):
    if not check_role('company'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("DELETE FROM drives WHERE id=? AND company_id=?", (drive_id, session['company_id']))
    conn.commit()
    flash("Drive permanently removed.", "success")
    return redirect(url_for('company.company_dashboard'))

@company_bp.route('/company/drive/<int:drive_id>/applications')
def view_applications(drive_id):
    if not check_role('company'): return redirect(url_for('auth.login'))
    
    conn = db.get_db()
    drive = conn.execute("SELECT * FROM drives WHERE id = ? AND company_id = ?", (drive_id, session['company_id'])).fetchone()
    if not drive:
        flash("Unauthorized or drive does not exist.", "error")
        return redirect(url_for('company.company_dashboard'))
        
    applications = conn.execute("""
        SELECT applications.id, applications.status, users.username as student_name
        FROM applications
        JOIN students ON applications.student_id = students.id
        JOIN users ON students.user_id = users.id
        WHERE applications.drive_id = ?
    """, (drive_id,)).fetchall()
    
    return render_template('view_applications.html', drive=dict(drive), applications=[dict(app) for app in applications])

@company_bp.route('/company/application/<int:app_id>/update', methods=['POST'])
def update_application(app_id):
    if not check_role('company'): return redirect(url_for('auth.login'))
    
    new_status = request.form.get('status')
    drive_id = request.form.get('drive_id')
    
    conn = db.get_db()
    conn.execute("UPDATE applications SET status = ? WHERE id = ?", (new_status, app_id))
    conn.commit()
    
    flash(f"Application status updated to {new_status}.", "success")
    return redirect(url_for('company.view_applications', drive_id=drive_id))
