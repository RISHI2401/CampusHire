from flask import Blueprint, session, render_template, redirect, url_for, request, flash
import db
from helpers import check_role

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
def admin_dashboard():
    """Allows Admin to view stats, pending companies, drives, and search users."""
    if not check_role('admin'): return redirect(url_for('auth.login'))
        
    conn = db.get_db()
    cursor = conn.cursor()
    
    # Counts
    student_count = cursor.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0]
    company_count = cursor.execute("SELECT COUNT(*) FROM users WHERE role='company'").fetchone()[0]
    drive_count = cursor.execute("SELECT COUNT(*) FROM drives").fetchone()[0]
    app_count = cursor.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    stats = {'students': student_count, 'companies': company_count, 'drives': drive_count, 'apps': app_count}
    
    # Fetch pending companies
    cursor.execute("SELECT * FROM users WHERE role = 'company' AND status = 'pending'")
    pending_companies = [dict(row) for row in cursor.fetchall()]
    
    # Fetch pending drives
    cursor.execute("""
        SELECT drives.id, drives.title, drives.description, companies.company_name 
        FROM drives 
        JOIN companies ON drives.company_id = companies.id 
        WHERE drives.status = 'pending'
    """)
    pending_drives = [dict(row) for row in cursor.fetchall()]
    
    # Search Implementation across students and companies
    search_query = request.args.get('q', '')
    users_result = []
    if search_query:
        cursor.execute("""
            SELECT u.id, u.username, u.role, u.status, s.contact, s.branch, c.company_name 
            FROM users u
            LEFT JOIN students s ON u.id = s.user_id
            LEFT JOIN companies c ON u.id = c.user_id
            WHERE u.role != 'admin' AND (
                u.username LIKE ? 
                OR s.contact LIKE ?
                OR s.branch LIKE ?
                OR c.company_name LIKE ?
            )
        """, (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
        users_result = [dict(row) for row in cursor.fetchall()]
    
    return render_template('admin_dashboard.html', 
                            companies=pending_companies, 
                            drives=pending_drives, 
                            users=users_result, 
                            search_query=search_query,
                            stats=stats)

@admin_bp.route('/admin/blacklist_user/<int:user_id>', methods=['POST'])
def blacklist_user(user_id):
    if not check_role('admin'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("UPDATE users SET status = 'blacklisted' WHERE id = ?", (user_id,))
    conn.commit()
    flash("User account securely deactivated.", "success")
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/view_all')
def view_all():
    if not check_role('admin'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    drives = conn.execute("""
        SELECT drives.*, companies.company_name 
        FROM drives 
        JOIN companies ON drives.company_id = companies.id
    """).fetchall()
    
    applications = conn.execute("""
        SELECT applications.*, drives.title as drive_title, users.username as student_name
        FROM applications 
        JOIN drives ON applications.drive_id = drives.id
        JOIN students ON applications.student_id = students.id
        JOIN users ON students.user_id = users.id
    """).fetchall()
    
    return render_template('admin_view_all.html', drives=[dict(d) for d in drives], applications=[dict(a) for a in applications])

@admin_bp.route('/admin/approve_company/<int:user_id>', methods=['POST'])
def approve_company(user_id):
    if not check_role('admin'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("UPDATE users SET status = 'active' WHERE id = ?", (user_id,))
    conn.commit()
    flash("Company approved successfully.", "success")
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/reject_company/<int:user_id>', methods=['POST'])
def reject_company(user_id):
    if not check_role('admin'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    flash("Company rejected and removed.", "success")
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/approve_drive/<int:drive_id>', methods=['POST'])
def approve_drive(drive_id):
    if not check_role('admin'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("UPDATE drives SET status = 'approved' WHERE id = ?", (drive_id,))
    conn.commit()
    flash("Drive approved successfully.", "success")
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/reject_drive/<int:drive_id>', methods=['POST'])
def reject_drive(drive_id):
    if not check_role('admin'): return redirect(url_for('auth.login'))
    conn = db.get_db()
    conn.execute("DELETE FROM drives WHERE id = ?", (drive_id,))
    conn.commit()
    flash("Drive rejected and removed.", "success")
    return redirect(url_for('admin.admin_dashboard'))
