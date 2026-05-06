from flask import session, flash

def check_role(required_role):
    """
    Simple helper to centrally validate user roles.
    Returns True if role matches, False otherwise.
    """
    if session.get('role') != required_role:
        flash(f"Access Denied: You must be a {required_role} to view this area.", "error")
        return False
    return True
