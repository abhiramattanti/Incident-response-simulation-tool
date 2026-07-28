import hashlib
import random

MOCK_C2_IPS = {
    "185.220.101.5": {"reputation": "MALICIOUS", "country": "Russia", "threat_actor": "LockBit Ransomware Group", "score": 98, "abuse_reports": 412},
    "192.99.142.88": {"reputation": "MALICIOUS", "country": "Canada", "threat_actor": "Cobalt Strike C2", "score": 95, "abuse_reports": 280},
    "45.154.255.89": {"reputation": "MALICIOUS", "country": "Netherlands", "threat_actor": "SQLMap Botnet", "score": 88, "abuse_reports": 190},
    "103.253.144.11": {"reputation": "SUSPICIOUS", "country": "Vietnam", "threat_actor": "XSS Cookie Exfiltrator", "score": 75, "abuse_reports": 84},
    "198.51.100.42": {"reputation": "MALICIOUS", "country": "Nigeria", "threat_actor": "BEC Phishing Campaign", "score": 91, "abuse_reports": 310},
    "8.8.8.8": {"reputation": "CLEAN", "country": "United States", "threat_actor": "Google Public DNS", "score": 0, "abuse_reports": 0},
    "1.1.1.1": {"reputation": "CLEAN", "country": "Australia", "threat_actor": "Cloudflare DNS", "score": 0, "abuse_reports": 0}
}

MOCK_HASHES = {
    "7c4a8d09e12b489a71f00a2b4e6d89ef": {"malware_name": "Win32/LockBit.Ransomware.C", "detection_ratio": "64/70", "threat_type": "Ransomware"},
    "89ab01cd90ef123456789abcde012345": {"malware_name": "Trojan.CobaltStrike.Beacon", "detection_ratio": "58/70", "threat_type": "C2 Loader"},
    "e11098679f291079d8c971e4a3b8398e": {"malware_name": "Text.RansomNote.LockBit", "detection_ratio": "12/70", "threat_type": "Ransom Note"}
}

def lookup_ip(ip_address):
    """Simulates VirusTotal / AbuseIPDB / GeoIP lookup for IP addresses."""
    if ip_address in MOCK_C2_IPS:
        return MOCK_C2_IPS[ip_address]
    
    # Generate deterministic mock data for unknown external IPs
    is_internal = ip_address.startswith("10.") or ip_address.startswith("192.168.") or ip_address.startswith("172.16.")
    if is_internal:
        return {"reputation": "INTERNAL", "country": "Local Subnet", "threat_actor": "Internal Host", "score": 0, "abuse_reports": 0}
    
    score = random.randint(30, 85)
    return {
        "reputation": "SUSPICIOUS" if score > 50 else "CLEAN",
        "country": random.choice(["United States", "Germany", "China", "Brazil", "Romania"]),
        "threat_actor": "Unknown Threat Actor",
        "score": score,
        "abuse_reports": random.randint(5, 60)
    }

def lookup_hash(file_hash):
    """Simulates VirusTotal Hash Inspection."""
    clean_hash = file_hash.strip().lower()
    if clean_hash in MOCK_HASHES:
        return MOCK_HASHES[clean_hash]
    
    return {
        "malware_name": "Generic.Heuristic.Trojan",
        "detection_ratio": "38/70",
        "threat_type": "Suspicious Executable"
    }

def get_threat_intel_feed():
    """Returns dynamic simulated global threat intelligence feed."""
    return [
        {"id": "CVE-2026-1042", "title": "Critical RCE in Enterprise SSL Gateway", "severity": "CRITICAL", "cvss": 9.8, "date": "2026-07-26"},
        {"id": "CVE-2026-8911", "title": "Zero-Day Privilege Escalation in Linux Kernel", "severity": "HIGH", "cvss": 8.4, "date": "2026-07-25"},
        {"id": "THREAT-ACTOR-89", "title": "LockBit 3.0 Campaign Targeting Healthcare Systems", "severity": "CRITICAL", "cvss": 10.0, "date": "2026-07-24"},
        {"id": "IOC-ALERT-012", "title": "Active Cobalt Strike C2 Infrastructure Identified in AS14061", "severity": "HIGH", "cvss": 8.8, "date": "2026-07-23"}
    ]

def get_ai_scenario_recommendations(user):
    """Simulates AI recommendation algorithm based on user XP and performance."""
    if user.xp < 500:
        return ["Stored XSS Session Hijacking", "Active Directory Brute Force", "Cloud Misconfiguration - S3 Bucket"]
    elif user.xp < 1500:
        return ["Enterprise Ransomware Outbreak", "Spear Phishing via Cobalt Strike", "Linux Privilege Escalation via SUID"]
    else:
        return ["Advanced Persistent Threat (APT29)", "Zero-Day Remote Code Execution", "DNS Tunneling Covert Exfiltration"]
