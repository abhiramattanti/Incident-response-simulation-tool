from functools import wraps
from flask import flash, redirect, url_for, abort
from flask_login import current_user

def role_required(allowed_roles):
    """
    Decorator to restrict route access based on user roles.
    allowed_roles can be a string or list of strings.
    """
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if not current_user.has_role(allowed_roles):
                flash('Unauthorized access: You do not have permission to view this resource.', 'danger')
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    return role_required(['Admin'])(f)
