from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, User, Role, Scenario, SimulationSession, AuditLog, PhaseDecision
from utils.auth_decorators import admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_scenarios = Scenario.query.count()
    total_simulations = SimulationSession.query.count()
    completed_simulations = SimulationSession.query.filter_by(is_completed=True).count()

    recent_sessions = SimulationSession.query.order_by(SimulationSession.started_at.desc()).limit(10).all()
    audit_logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(8).all()

    # Category breakdown for charts
    category_counts = {}
    for s in Scenario.query.all():
        category_counts[s.category] = category_counts.get(s.category, 0) + 1

    return render_template(
        'admin/dashboard.html',
        total_users=total_users,
        total_scenarios=total_scenarios,
        total_simulations=total_simulations,
        completed_simulations=completed_simulations,
        recent_sessions=recent_sessions,
        audit_logs=audit_logs,
        category_counts=category_counts
    )

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    users_list = User.query.all()
    roles = Role.query.all()
    return render_template('admin/users.html', users=users_list, roles=roles)

@admin_bp.route('/user/<int:user_id>/update-role', methods=['POST'])
@login_required
@admin_required
def update_user_role(user_id):
    user = User.query.get_or_404(user_id)
    new_role_id = request.form.get('role_id')
    if new_role_id:
        user.role_id = int(new_role_id)
        db.session.commit()
        flash(f"Updated role for user {user.username}.", 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/scenarios')
@login_required
@admin_required
def scenarios():
    scenarios_list = Scenario.query.all()
    return render_template('admin/scenarios.html', scenarios=scenarios_list)

@admin_bp.route('/scenario/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_scenario():
    if request.method == 'POST':
        title = request.form.get('title')
        category = request.form.get('category')
        severity = request.form.get('severity')
        difficulty = request.form.get('difficulty')
        description = request.form.get('description')
        mitre_tactics = request.form.get('mitre_tactics')
        mitre_techniques = request.form.get('mitre_techniques')
        recommended_tools = request.form.get('recommended_tools')

        scenario = Scenario(
            title=title,
            category=category,
            severity=severity,
            difficulty=difficulty,
            description=description,
            mitre_tactics=mitre_tactics,
            mitre_techniques=mitre_techniques,
            recommended_tools=recommended_tools,
            points_max=700
        )
        db.session.add(scenario)
        db.session.commit()
        flash(f"Scenario '{title}' created successfully! Add NIST decision points below.", 'success')
        return redirect(url_for('admin.edit_scenario', scenario_id=scenario.id))

    return render_template('admin/scenario_editor.html', scenario=None)

@admin_bp.route('/scenario/<int:scenario_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_scenario(scenario_id):
    scenario = Scenario.query.get_or_404(scenario_id)

    if request.method == 'POST':
        scenario.title = request.form.get('title')
        scenario.category = request.form.get('category')
        scenario.severity = request.form.get('severity')
        scenario.difficulty = request.form.get('difficulty')
        scenario.description = request.form.get('description')
        scenario.mitre_tactics = request.form.get('mitre_tactics')
        scenario.mitre_techniques = request.form.get('mitre_techniques')
        scenario.recommended_tools = request.form.get('recommended_tools')

        db.session.commit()
        flash(f"Updated scenario '{scenario.title}'.", 'success')
        return redirect(url_for('admin.scenarios'))

    return render_template('admin/scenario_editor.html', scenario=scenario)

@admin_bp.route('/scenario/<int:scenario_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_scenario(scenario_id):
    scenario = Scenario.query.get_or_404(scenario_id)
    title = scenario.title
    db.session.delete(scenario)
    db.session.commit()
    flash(f"Scenario '{title}' deleted.", 'info')
    return redirect(url_for('admin.scenarios'))

@admin_bp.route('/logs')
@login_required
@admin_required
def audit_logs():
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    return render_template('admin/logs.html', logs=logs)
