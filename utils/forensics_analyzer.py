import hashlib
import re

def analyze_email_header(raw_header):
    """
    Parses raw email header text and extracts authentication results, IPs, and routing hops.
    """
    spf_match = re.search(r'spf=(\w+)', raw_header, re.IGNORECASE)
    dkim_match = re.search(r'dkim=(\w+)', raw_header, re.IGNORECASE)
    from_match = re.search(r'From:\s*(.+)', raw_header, re.IGNORECASE)
    subject_match = re.search(r'Subject:\s*(.+)', raw_header, re.IGNORECASE)
    ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', raw_header)

    spf = spf_match.group(1).upper() if spf_match else "UNKNOWN"
    dkim = dkim_match.group(1).upper() if dkim_match else "UNKNOWN"
    sender = from_match.group(1).strip() if from_match else "Unknown Sender"
    subject = subject_match.group(1).strip() if subject_match else "No Subject"
    orig_ip = ip_match.group(1) if ip_match else "127.0.0.1"

    is_phishing = (spf == "FAIL" or dkim == "FAIL" or "verify" in sender.lower() or "bank" in sender.lower())

    return {
        'sender': sender,
        'subject': subject,
        'originating_ip': orig_ip,
        'spf_result': spf,
        'dkim_result': dkim,
        'is_suspicious': is_phishing,
        'recommendation': "FLAG AS SPAM/PHISHING" if is_phishing else "AUTHENTICATED LEGITIMATE"
    }

def crack_hash(target_hash):
    """
    Simulates a dictionary hash cracking attack against MD5 / SHA256 hashes.
    """
    target = target_hash.strip().lower()
    common_passwords = [
        "password", "123456", "admin", "admin123", "password123", 
        "welcome", "login", "cyber123", "Pass1234", "Summer2026!", "LockBit2026"
    ]

    for word in common_passwords:
        md5_val = hashlib.md5(word.encode()).hexdigest()
        sha256_val = hashlib.sha256(word.encode()).hexdigest()

        if target == md5_val or target == sha256_val:
            return {'found': True, 'plaintext': word, 'algorithm': 'MD5' if target == md5_val else 'SHA-256'}

    return {'found': False, 'plaintext': None, 'algorithm': 'Unknown'}

def generate_hashes(text_data):
    """Generates MD5, SHA1, and SHA256 hashes for string content."""
    data_bytes = text_data.encode('utf-8')
    return {
        'md5': hashlib.md5(data_bytes).hexdigest(),
        'sha1': hashlib.sha1(data_bytes).hexdigest(),
        'sha256': hashlib.sha256(data_bytes).hexdigest()
    }

def match_yara_sigma(rule_text, sample_text):
    """
    Simulates YARA and Sigma rule execution against log/file sample.
    """
    rule_lower = rule_text.lower()
    sample_lower = sample_text.lower()

    # Extract keywords from rule
    keywords = [word.strip('"\'') for word in re.findall(r'"([^"]*)"|\'([^\']*)\'', rule_text)]
    if not keywords:
        keywords = [w for w in rule_lower.split() if len(w) > 4]

    matched_keywords = [kw for kw in keywords if kw.lower() in sample_lower]
    is_match = len(matched_keywords) > 0

    return {
        'matched': is_match,
        'match_count': len(matched_keywords),
        'matched_strings': matched_keywords,
        'confidence': 'HIGH' if len(matched_keywords) >= 2 else ('MEDIUM' if is_match else 'NONE')
    }
