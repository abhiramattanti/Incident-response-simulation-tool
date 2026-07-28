from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Scenario, SimulationSession, User, Badge, UserBadge
from utils.threat_intel import get_ai_scenario_recommendations

user_bp = Blueprint('user', __name__)

@user_bp.route('/')
@user_bp.route('/dashboard')
@login_required
def dashboard():
    active_sessions = SimulationSession.query.filter_by(
        user_id=current_user.id, is_completed=False
    ).order_by(SimulationSession.started_at.desc()).all()

    completed_sessions = SimulationSession.query.filter_by(
        user_id=current_user.id, is_completed=True
    ).order_by(SimulationSession.completed_at.desc()).all()

    user_badges = UserBadge.query.filter_by(user_id=current_user.id).all()
    recommendations = get_ai_scenario_recommendations(current_user)

    return render_template(
        'dashboard/index.html',
        active_sessions=active_sessions,
        completed_sessions=completed_sessions,
        user_badges=user_badges,
        recommendations=recommendations
    )

@user_bp.route('/scenarios')
@login_required
def scenarios():
    category_filter = request.args.get('category')
    severity_filter = request.args.get('severity')

    query = Scenario.query
    if category_filter:
        query = query.filter_by(category=category_filter)
    if severity_filter:
        query = query.filter_by(severity=severity_filter)

    all_scenarios = query.all()
    categories = db.session.query(Scenario.category).distinct().all()

    return render_template('dashboard/scenarios.html', scenarios=all_scenarios, categories=[c[0] for c in categories])

@user_bp.route('/leaderboard')
@login_required
def leaderboard():
    top_users = User.query.order_by(User.xp.desc()).limit(20).all()
    return render_template('dashboard/leaderboard.html', top_users=top_users)

@user_bp.route('/achievements')
@login_required
def achievements():
    all_badges = Badge.query.all()
    user_badge_ids = [ub.badge_id for ub in UserBadge.query.filter_by(user_id=current_user.id).all()]
    return render_template('dashboard/achievements.html', badges=all_badges, user_badge_ids=user_badge_ids)
