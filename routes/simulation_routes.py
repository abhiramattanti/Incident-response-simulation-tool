from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Scenario, SimulationSession, SimulationProgress, PhaseDecision, LogEntry, EvidenceArtifact
from utils.simulation_engine import process_decision, NIST_PHASES

simulation_bp = Blueprint('simulation', __name__, url_prefix='/simulation')

@simulation_bp.route('/start/<int:scenario_id>', methods=['POST', 'GET'])
@login_required
def start_simulation(scenario_id):
    scenario = Scenario.query.get_or_404(scenario_id)

    # Check for existing ongoing session
    existing_session = SimulationSession.query.filter_by(
        user_id=current_user.id,
        scenario_id=scenario.id,
        is_completed=False
    ).first()

    if existing_session:
        return redirect(url_for('simulation.phase_view', session_id=existing_session.id))

    # Create new simulation session
    new_session = SimulationSession(
        user_id=current_user.id,
        scenario_id=scenario.id,
        current_phase='Preparation',
        score=0
    )
    db.session.add(new_session)
    db.session.commit()

    flash(f"Simulation '{scenario.title}' initialized! Phase 1: Preparation.", "success")
    return redirect(url_for('simulation.phase_view', session_id=new_session.id))

@simulation_bp.route('/room/<int:session_id>')
@login_required
def phase_view(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    if session.user_id != current_user.id and not current_user.has_role('Admin'):
        flash("Unauthorized simulation access.", "danger")
        return redirect(url_for('user.dashboard'))

    if session.is_completed:
        return redirect(url_for('simulation.results_view', session_id=session.id))

    scenario = db.session.get(Scenario, session.scenario_id)
    current_phase = session.current_phase

    decision = PhaseDecision.query.filter_by(
        scenario_id=scenario.id,
        nist_phase=current_phase
    ).first()

    logs = LogEntry.query.filter_by(scenario_id=scenario.id).all()
    evidence = EvidenceArtifact.query.filter_by(scenario_id=scenario.id).all()
    progress_history = SimulationProgress.query.filter_by(session_id=session.id).all()

    return render_template(
        'simulation/phase.html',
        session=session,
        scenario=scenario,
        decision=decision,
        current_phase=current_phase,
        nist_phases=NIST_PHASES,
        logs=logs,
        evidence=evidence,
        progress_history=progress_history
    )

@simulation_bp.route('/room/<int:session_id>/submit-decision', methods=['POST'])
@login_required
def submit_decision(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    if session.user_id != current_user.id and not current_user.has_role('Admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403

    selected_option = request.form.get('selected_option', '').strip()
    use_hint = request.form.get('use_hint', 'false').lower() == 'true'

    if not selected_option:
        return jsonify({'success': False, 'message': 'Please select an option.'}), 400

    result = process_decision(session, session.current_phase, selected_option, use_hint)
    return jsonify(result)

@simulation_bp.route('/room/<int:session_id>/hint', methods=['GET'])
@login_required
def get_hint(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    decision = PhaseDecision.query.filter_by(
        scenario_id=session.scenario_id,
        nist_phase=session.current_phase
    ).first()

    if decision and decision.hint:
        return jsonify({'success': True, 'hint': decision.hint})
    return jsonify({'success': False, 'hint': 'No specific hint available for this phase.'})

@simulation_bp.route('/results/<int:session_id>')
@login_required
def results_view(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    scenario = db.session.get(Scenario, session.scenario_id)
    progress_history = SimulationProgress.query.filter_by(session_id=session.id).all()

    correct_count = sum(1 for p in progress_history if p.is_correct)
    total_phases = len(NIST_PHASES)
    accuracy = int((correct_count / total_phases) * 100) if total_phases > 0 else 0

    return render_template(
        'simulation/results.html',
        session=session,
        scenario=scenario,
        progress_history=progress_history,
        accuracy=accuracy
    )

@simulation_bp.route('/reset/<int:session_id>', methods=['POST'])
@login_required
def reset_simulation(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    scenario_id = session.scenario_id
    db.session.delete(session)
    db.session.commit()

    flash("Simulation reset. You can now restart with fresh choices.", "info")
    return redirect(url_for('simulation.start_simulation', scenario_id=scenario_id))
