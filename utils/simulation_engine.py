import datetime
from models import db, SimulationSession, SimulationProgress, PhaseDecision, User, UserBadge, Badge

NIST_PHASES = [
    "Preparation",
    "Detection",
    "Analysis",
    "Containment",
    "Eradication",
    "Recovery",
    "Lessons Learned"
]

def process_decision(session, nist_phase, selected_option, use_hint=False):
    """
    Evaluates a user's decision for a specific NIST phase in a simulation session.
    Calculates score deltas, updates session state, and advances to next phase.
    """
    decision = PhaseDecision.query.filter_by(
        scenario_id=session.scenario_id,
        nist_phase=nist_phase
    ).first()

    if not decision:
        return {'success': False, 'message': 'Decision node not found for this phase.'}

    is_correct = (selected_option.strip().upper() == decision.correct_option.strip().upper())
    
    score_delta = decision.score_weight if is_correct else -50
    if use_hint:
        score_delta -= 20
        session.hints_used += 1

    # Update session score
    session.score += score_delta

    # Record progress entry
    progress = SimulationProgress(
        session_id=session.id,
        nist_phase=nist_phase,
        selected_option=selected_option.upper(),
        is_correct=is_correct,
        score_delta=score_delta
    )
    db.session.add(progress)

    # Determine next phase in NIST lifecycle
    current_idx = NIST_PHASES.index(nist_phase) if nist_phase in NIST_PHASES else 0
    if current_idx + 1 < len(NIST_PHASES):
        session.current_phase = NIST_PHASES[current_idx + 1]
    else:
        # Simulation complete
        session.current_phase = "Completed"
        session.is_completed = True
        session.completed_at = datetime.datetime.now(datetime.timezone.utc)

        # Update User XP and Rank
        user = db.session.get(User, session.user_id)
        if user:
            earned_xp = max(50, session.score)
            user.xp += earned_xp
            user.update_rank()
            check_and_award_badges(user, session)

    db.session.commit()

    return {
        'success': True,
        'is_correct': is_correct,
        'correct_option': decision.correct_option,
        'explanation': decision.explanation,
        'score_delta': score_delta,
        'total_score': session.score,
        'next_phase': session.current_phase,
        'is_completed': session.is_completed
    }

def check_and_award_badges(user, session):
    """Awards badges based on user milestones and performance."""
    # First Responder Badge
    if user.simulations and len(user.simulations) >= 1:
        award_badge(user.id, 'First Responder')

    # Category specific badges
    if session.scenario and session.scenario.category == 'Ransomware' and session.score >= 500:
        award_badge(user.id, 'Ransomware Slayer')

    # Rank based badges
    if user.rank == 'Platinum':
        award_badge(user.id, 'SOC Commander')

def award_badge(user_id, badge_name):
    badge = Badge.query.filter_by(name=badge_name).first()
    if badge:
        existing = UserBadge.query.filter_by(user_id=user_id, badge_id=badge.id).first()
        if not existing:
            ub = UserBadge(user_id=user_id, badge_id=badge.id)
            db.session.add(ub)
