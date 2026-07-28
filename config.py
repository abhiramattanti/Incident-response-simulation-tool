import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'cyber-ir-sim-secret-key-2026-super-secure-key'
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database Configuration (SQLite by default, MySQL compatible)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f"sqlite:///{os.path.join(BASE_DIR, 'cyber_ir.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Application Paths
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    REPORT_FOLDER = os.path.join(BASE_DIR, 'reports')
    
    # Security Configurations
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max file upload limit
    
    # Gamification Settings
    RANK_THRESHOLD_BRONZE = 0
    RANK_THRESHOLD_SILVER = 500
    RANK_THRESHOLD_GOLD = 1500
    RANK_THRESHOLD_PLATINUM = 3000

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True

config_by_name = {
    'dev': DevelopmentConfig,
    'prod': ProductionConfig,
    'default': DevelopmentConfig
}
