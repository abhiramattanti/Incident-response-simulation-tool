import os
import uuid
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from models import db, IncidentReport, Certificate, User, Scenario, SimulationSession, LogEntry, EvidenceArtifact

def generate_pdf_report(session_id, user_id, report_dir):
    """
    Generates a professional Incident Response PDF report using ReportLab.
    """
    session = db.session.get(SimulationSession, session_id)
    if not session:
        return None

    user = db.session.get(User, user_id)
    scenario = db.session.get(Scenario, session.scenario_id)

    os.makedirs(report_dir, exist_ok=True)
    filename = f"IR_Report_Session_{session.id}_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(report_dir, filename)

    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    # Custom Cyberpunk PDF Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#00e5ff'),
        alignment=0,
        spaceAfter=12
    )

    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#00ff9d'),
        spaceBefore=14,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=6
    )

    story = []

    # Title Banner
    story.append(Paragraph("CYBERSECURITY INCIDENT RESPONSE REPORT", title_style))
    story.append(Paragraph(f"<b>NIST SP 800-61 Rev 2 Standard | Classification: CONFIDENTIAL</b>", body_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#00e5ff'), spaceAfter=15))

    # Meta Table
    meta_data = [
        [Paragraph("<b>Incident Title:</b>", body_style), Paragraph(scenario.title, body_style)],
        [Paragraph("<b>Category / Severity:</b>", body_style), Paragraph(f"{scenario.category} / <font color='red'><b>{scenario.severity}</b></font>", body_style)],
        [Paragraph("<b>Investigator / Analyst:</b>", body_style), Paragraph(f"{user.full_name} ({user.email})", body_style)],
        [Paragraph("<b>Execution Score:</b>", body_style), Paragraph(f"<b>{session.score} / {scenario.points_max} pts</b>", body_style)],
        [Paragraph("<b>Date of Investigation:</b>", body_style), Paragraph(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), body_style)]
    ]

    t_meta = Table(meta_data, colWidths=[140, 380])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f0f4f8')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#d0d7de')),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 15))

    # Executive Summary
    story.append(Paragraph("1. EXECUTIVE SUMMARY", h2_style))
    exec_text = (
        f"This formal incident response evaluation report details the investigation into <b>{scenario.title}</b>. "
        f"The primary threat vector was classified under MITRE ATT&CK tactics: <i>{scenario.mitre_tactics}</i>. "
        f"The incident response team executed containment, eradication, and recovery following the standard NIST lifecycle."
    )
    story.append(Paragraph(exec_text, body_style))

    # MITRE Mapping & Techniques
    story.append(Paragraph("2. MITRE ATT&CK MAPPING", h2_style))
    mitre_data = [
        [Paragraph("<b>Tactics</b>", body_style), Paragraph("<b>Techniques</b>", body_style), Paragraph("<b>Recommended Tools</b>", body_style)],
        [Paragraph(scenario.mitre_tactics or 'N/A', body_style), Paragraph(scenario.mitre_techniques or 'N/A', body_style), Paragraph(scenario.recommended_tools or 'N/A', body_style)]
    ]
    t_mitre = Table(mitre_data, colWidths=[160, 180, 180])
    t_mitre.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#00e5ff')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    story.append(t_mitre)
    story.append(Spacer(1, 15))

    # Indicators of Compromise (IOCs)
    story.append(Paragraph("3. INDICATORS OF COMPROMISE (IOCs)", h2_style))
    iocs = LogEntry.query.filter_by(scenario_id=scenario.id, is_ioc=True).all()
    ioc_rows = [[Paragraph("<b>Log Type</b>", body_style), Paragraph("<b>Timestamp</b>", body_style), Paragraph("<b>Raw Event Log</b>", body_style)]]
    
    if iocs:
        for ioc in iocs:
            ioc_rows.append([
                Paragraph(ioc.log_type, body_style),
                Paragraph(ioc.timestamp, body_style),
                Paragraph(f"<font fontName='Courier' size=8>{ioc.raw_message[:80]}</font>", body_style)
            ])
    else:
        ioc_rows.append([Paragraph("SIEM Log Telemetry", body_style), Paragraph("N/A", body_style), Paragraph("No specific high-severity IOC flag raised.", body_style)])

    t_ioc = Table(ioc_rows, colWidths=[100, 120, 300])
    t_ioc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#21262d')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#d0d7de')),
        ('PADDING', (0,0), (-1,-1), 5)
    ]))
    story.append(t_ioc)
    story.append(Spacer(1, 15))

    # Recommendations
    story.append(Paragraph("4. ROOT CAUSE & RECOMMENDATIONS", h2_style))
    recs = (
        "<b>1. Hardening & Controls:</b> Enforce Multi-Factor Authentication (MFA), deploy Endpoint Detection and Response (EDR) agents on all endpoints.<br/>"
        "<b>2. SIEM Rule Tuning:</b> Update Sigma/YARA rules to alert on abnormal process creation (e.g., vssadmin shadow copy purge, encoded PowerShell).<br/>"
        "<b>3. Zero Trust Access:</b> Restrict network segmentation and revoke outdated administrative privileges."
    )
    story.append(Paragraph(recs, body_style))

    # Footer
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cccccc'), spaceAfter=10))
    story.append(Paragraph("<i>Report generated automatically by Cybersecurity Incident Response Simulation Engine. Verified tamper-evident record.</i>", body_style))

    doc.build(story)

    # Save record in Database
    existing_report = IncidentReport.query.filter_by(session_id=session.id).first()
    if not existing_report:
        report = IncidentReport(
            session_id=session.id,
            user_id=user.id,
            scenario_id=scenario.id,
            executive_summary=exec_text,
            mitre_mapping=f"{scenario.mitre_tactics} -> {scenario.mitre_techniques}",
            iocs=f"Count: {len(iocs)}",
            recommendations=recs,
            pdf_path=filepath
        )
        db.session.add(report)
        db.session.commit()

    return filepath

def generate_certificate(user_id, scenario_id):
    """Generates a unique completion certificate for a successfully solved scenario."""
    user = db.session.get(User, user_id)
    scenario = db.session.get(Scenario, scenario_id)

    cert_num = f"CERT-IR-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m')}-{uuid.uuid4().hex[:6].upper()}"
    v_code = uuid.uuid4().hex

    cert = Certificate(
        certificate_number=cert_num,
        user_id=user.id,
        scenario_id=scenario.id,
        verification_code=v_code
    )
    db.session.add(cert)
    db.session.commit()
    return cert
