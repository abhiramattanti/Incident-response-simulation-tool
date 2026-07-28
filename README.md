# Cybersecurity Incident Response Simulation Tool

An enterprise-grade, portfolio-ready **Cybersecurity Incident Response Simulation Platform** designed for campus placements, VAPT/SOC Analyst role demonstrations, and academic presentation. Built strictly around **NIST SP 800-61 Rev 2**, **MITRE ATT&CK Enterprise Framework**, **Cyber Kill Chain**, and **OWASP Top 10**.

---

## 🌟 Key Features

1. **20 Pre-Built Realistic Incident Scenarios**:
   - Ransomware (LockBit 3.0), Spear Phishing (Cobalt Strike), BEC, SQL Injection, Stored XSS, Insider Threat, LSASS Credential Dumping, Password Spraying, Volumetric DDoS, Healthcare Data Breach, Linux PrivEsc (Pwnkit), Web Shell, Supply Chain, Cloud S3 Misconfiguration, Fileless PowerShell, Air-Gapped USB SCADA, APT29 Cyber Espionage, DNS Tunneling, Zero-Day Log4Shell, and Cryptojacking.
2. **NIST SP 800-61 Rev 2 Workflow Engine**:
   - Interactive 7-phase step progression: **Preparation** $\rightarrow$ **Detection** $\rightarrow$ **Analysis** $\rightarrow$ **Containment** $\rightarrow$ **Eradication** $\rightarrow$ **Recovery** $\rightarrow$ **Lessons Learned**.
3. **Interactive Investigation Workbenches**:
   - **SIEM Log Analysis**: Telemetry filtering for Windows Event Logs, Sysmon, Linux auditd, Apache/Nginx, Firewall, CloudTrail with IOC highlighting.
   - **Digital Forensics Suite**: Memory dumps, Registry hives, Disk hashes, File metadata.
   - **Network Traffic Inspector**: Wireshark-style PCAP visualizer, TCP streams, DNS queries.
4. **Gamification & Ranking**:
   - XP Points system, Badges (First Responder, Ransomware Slayer, Forensic Master, SOC Commander), and Leaderboard ranking (Bronze, Silver, Gold, Platinum).
5. **Report & Certificate Generator**:
   - ReportLab PDF Exporter generating official Incident Response Reports with Executive Summary, MITRE Matrix, IOC Table, and Root Cause Analysis.
   - Verifiable Certificate Generator with unique serial numbers and public validation portal.
6. **SOC Analyst Toolkit**:
   - Threat Intel IP & Hash lookup simulator (VirusTotal / AbuseIPDB / GeoIP), YARA / Sigma Rule Sandbox, Hash Cracker & Generator, Email Header Inspector.
7. **Cyberpunk Dark UI/UX**:
   - Glassmorphic design with Tailwind CSS, custom neon accents, smooth animations, and responsive layout.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, ReportLab, Werkzeug
- **Frontend**: HTML5, Tailwind CSS, Custom Glassmorphism CSS, FontAwesome 6, ApexCharts, Chart.js, Vanilla JS
- **Database**: SQLite (default development) / MySQL (production ready)

---

## 🚀 Setup & Execution Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize & Seed Database
```bash
python database.py
```
*This automatically populates the SQLite database (`cyber_ir.db`) with 20 incident scenarios, roles, default users, badges, evidence artifacts, and telemetry logs.*

### 3. Run Development Server
```bash
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 🔑 Default Credentials

| User Role | Email | Password | Role Access |
|---|---|---|---|
| **Admin** | `admin@incidentresponse.io` | `Admin@123456` | Full System & Scenario Admin |
| **SOC Analyst** | `analyst@incidentresponse.io` | `Analyst@123456` | Lead Analyst Access |
| **Incident Manager** | `manager@incidentresponse.io` | `Manager@123456` | Incident Management Console |
| **Student / User** | `student@incidentresponse.io` | `Student@123456` | Simulation Cadet Access |
