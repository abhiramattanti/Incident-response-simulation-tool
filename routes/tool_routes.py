from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from utils.threat_intel import lookup_ip, lookup_hash, get_threat_intel_feed
from utils.forensics_analyzer import analyze_email_header, crack_hash, generate_hashes, match_yara_sigma

tool_bp = Blueprint('tools', __name__, url_prefix='/tools')

@tool_bp.route('/')
@tool_bp.route('/soc')
@login_required
def soc_tools():
    intel_feed = get_threat_intel_feed()
    return render_template('tools/soc_tools.html', intel_feed=intel_feed)

@tool_bp.route('/lookup-ip', methods=['POST'])
@login_required
def api_lookup_ip():
    ip_addr = request.json.get('ip', '').strip()
    if not ip_addr:
        return jsonify({'error': 'IP address required'}), 400
    res = lookup_ip(ip_addr)
    return jsonify(res)

@tool_bp.route('/lookup-hash', methods=['POST'])
@login_required
def api_lookup_hash():
    file_hash = request.json.get('hash', '').strip()
    if not file_hash:
        return jsonify({'error': 'Hash value required'}), 400
    res = lookup_hash(file_hash)
    return jsonify(res)

@tool_bp.route('/match-yara', methods=['POST'])
@login_required
def api_match_yara():
    rule = request.json.get('rule', '')
    sample = request.json.get('sample', '')
    res = match_yara_sigma(rule, sample)
    return jsonify(res)

@tool_bp.route('/crack-hash', methods=['POST'])
@login_required
def api_crack_hash():
    target_hash = request.json.get('hash', '').strip()
    res = crack_hash(target_hash)
    return jsonify(res)

@tool_bp.route('/analyze-email', methods=['POST'])
@login_required
def api_analyze_email():
    raw_header = request.json.get('header', '')
    res = analyze_email_header(raw_header)
    return jsonify(res)

@tool_bp.route('/generate-hashes', methods=['POST'])
@login_required
def api_generate_hashes():
    text = request.json.get('text', '')
    res = generate_hashes(text)
    return jsonify(res)
