import os
from flask import Blueprint, render_template, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from models import db, SimulationSession, IncidentReport, Certificate, Scenario, User, LogEntry
from utils.report_generator import generate_pdf_report, generate_certificate

report_bp = Blueprint('reports', __name__, url_prefix='/reports')

@report_bp.route('/view/<int:session_id>')
@login_required
def view_report(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    scenario = db.session.get(Scenario, session.scenario_id)
    user = db.session.get(User, session.user_id)
    iocs = LogEntry.query.filter_by(scenario_id=scenario.id, is_ioc=True).all()

    return render_template(
        'reports/report_view.html',
        session=session,
        scenario=scenario,
        user=user,
        iocs=iocs
    )

@report_bp.route('/download-pdf/<int:session_id>')
@login_required
def download_pdf(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    report_dir = current_app.config['REPORT_FOLDER']

    pdf_path = generate_pdf_report(session.id, current_user.id, report_dir)
    if pdf_path and os.path.exists(pdf_path):
        return send_file(pdf_path, as_attachment=True, download_name=f"Incident_Report_Session_{session.id}.pdf")
    else:
        flash("Failed to generate PDF report.", "danger")
        return redirect(url_for('reports.view_report', session_id=session_id))

@report_bp.route('/certificate/<int:session_id>')
@login_required
def view_certificate(session_id):
    session = SimulationSession.query.get_or_404(session_id)
    if not session.is_completed:
        flash("Please complete all 7 NIST phases to generate your certificate.", "warning")
        return redirect(url_for('simulation.phase_view', session_id=session.id))

    cert = Certificate.query.filter_by(user_id=current_user.id, scenario_id=session.scenario_id).first()
    if not cert:
        cert = generate_certificate(current_user.id, session.scenario_id)

    scenario = db.session.get(Scenario, session.scenario_id)

    return render_template(
        'reports/certificate.html',
        certificate=cert,
        user=current_user,
        scenario=scenario
    )

@report_bp.route('/verify/<string:verification_code>')
def verify_certificate(verification_code):
    cert = Certificate.query.filter_by(verification_code=verification_code).first()
    if cert:
        return render_template('reports/verify.html', certificate=cert, valid=True)
    return render_template('reports/verify.html', valid=False)
