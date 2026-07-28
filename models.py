import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

def get_utc_now():
    return datetime.datetime.now(datetime.timezone.utc)

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)  # Admin, SOC Analyst, Incident Manager, Student
    description = db.Column(db.String(255))
    users = db.relationship('User', backref='role', lazy=True)

    def __repr__(self):
        return f'<Role {self.name}>'


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(120))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False, default=4)
    xp = db.Column(db.Integer, default=0)
    rank = db.Column(db.String(30), default='Bronze')  # Bronze, Silver, Gold, Platinum
    created_at = db.Column(db.DateTime, default=get_utc_now)
    bio = db.Column(db.Text, nullable=True)

    simulations = db.relationship('SimulationSession', backref='user', lazy=True, cascade='all, delete-orphan')
    badges = db.relationship('UserBadge', backref='user', lazy=True, cascade='all, delete-orphan')
    reports = db.relationship('IncidentReport', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def update_rank(self):
        if self.xp >= 3000:
            self.rank = 'Platinum'
        elif self.xp >= 1500:
            self.rank = 'Gold'
        elif self.xp >= 500:
            self.rank = 'Silver'
        else:
            self.rank = 'Bronze'

    def has_role(self, role_names):
        if isinstance(role_names, str):
            role_names = [role_names]
        return self.role and self.role.name in role_names


class Scenario(db.Model):
    __tablename__ = 'scenarios'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Ransomware, Phishing, SQLi, APT, etc.
    severity = db.Column(db.String(20), nullable=False, default='High')  # Low, Medium, High, Critical
    description = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), default='Intermediate')  # Beginner, Intermediate, Advanced, Expert
    points_max = db.Column(db.Integer, default=700)
    mitre_tactics = db.Column(db.String(255))
    mitre_techniques = db.Column(db.String(255))
    recommended_tools = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=get_utc_now)

    decisions = db.relationship('PhaseDecision', backref='scenario', lazy=True, cascade='all, delete-orphan')
    evidence = db.relationship('EvidenceArtifact', backref='scenario', lazy=True, cascade='all, delete-orphan')
    logs = db.relationship('LogEntry', backref='scenario', lazy=True, cascade='all, delete-orphan')


class PhaseDecision(db.Model):
    __tablename__ = 'phase_decisions'
    id = db.Column(db.Integer, primary_key=True)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    nist_phase = db.Column(db.String(40), nullable=False)  # Preparation, Detection, Analysis, Containment, Eradication, Recovery, Lessons Learned
    order_index = db.Column(db.Integer, default=1)
    question = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.Text, nullable=False)
    option_b = db.Column(db.Text, nullable=False)
    option_c = db.Column(db.Text, nullable=False)
    option_d = db.Column(db.Text, nullable=False)
    correct_option = db.Column(db.String(5), nullable=False)  # A, B, C, D
    explanation = db.Column(db.Text, nullable=False)
    score_weight = db.Column(db.Integer, default=100)
    hint = db.Column(db.Text, nullable=True)


class SimulationSession(db.Model):
    __tablename__ = 'simulation_sessions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    current_phase = db.Column(db.String(40), default='Preparation')
    score = db.Column(db.Integer, default=0)
    is_completed = db.Column(db.Boolean, default=False)
    started_at = db.Column(db.DateTime, default=get_utc_now)
    completed_at = db.Column(db.DateTime, nullable=True)
    hints_used = db.Column(db.Integer, default=0)

    scenario = db.relationship('Scenario')
    progress = db.relationship('SimulationProgress', backref='session', lazy=True, cascade='all, delete-orphan')


class SimulationProgress(db.Model):
    __tablename__ = 'simulation_progress'
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('simulation_sessions.id'), nullable=False)
    nist_phase = db.Column(db.String(40), nullable=False)
    selected_option = db.Column(db.String(5), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)
    score_delta = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, default=get_utc_now)


class EvidenceArtifact(db.Model):
    __tablename__ = 'evidence_artifacts'
    id = db.Column(db.Integer, primary_key=True)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    artifact_type = db.Column(db.String(50), nullable=False)  # Memory Dump, Disk Image, Registry Hive, PCAP, Email Header, Hash
    content = db.Column(db.Text, nullable=False)
    hash_md5 = db.Column(db.String(32))
    hash_sha256 = db.Column(db.String(64))
    description = db.Column(db.Text)


class LogEntry(db.Model):
    __tablename__ = 'log_entries'
    id = db.Column(db.Integer, primary_key=True)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    log_type = db.Column(db.String(50), nullable=False)  # Windows, Sysmon, Linux, Firewall, Apache, Nginx, VPN, CloudTrail
    timestamp = db.Column(db.String(50), nullable=False)
    source_ip = db.Column(db.String(50))
    dest_ip = db.Column(db.String(50))
    event_id = db.Column(db.String(20))
    level = db.Column(db.String(20), default='INFO')  # INFO, WARNING, ERROR, CRITICAL
    raw_message = db.Column(db.Text, nullable=False)
    is_ioc = db.Column(db.Boolean, default=False)


class Badge(db.Model):
    __tablename__ = 'badges'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    icon = db.Column(db.String(50), default='fa-shield-halved')
    xp_required = db.Column(db.Integer, default=100)


class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    awarded_at = db.Column(db.DateTime, default=get_utc_now)

    badge = db.relationship('Badge')


class IncidentReport(db.Model):
    __tablename__ = 'incident_reports'
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('simulation_sessions.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    executive_summary = db.Column(db.Text)
    mitre_mapping = db.Column(db.Text)
    iocs = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    pdf_path = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=get_utc_now)

    session = db.relationship('SimulationSession')
    scenario = db.relationship('Scenario')


class Certificate(db.Model):
    __tablename__ = 'certificates'
    id = db.Column(db.Integer, primary_key=True)
    certificate_number = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    issued_at = db.Column(db.DateTime, default=get_utc_now)
    verification_code = db.Column(db.String(64), unique=True, nullable=False)

    user = db.relationship('User')
    scenario = db.relationship('Scenario')


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=get_utc_now)
    ip_address = db.Column(db.String(50))
