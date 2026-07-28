import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import config_by_name
from models import db, User, Role
from database import init_db

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize Database & Login Manager
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register Blueprints
    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.user_routes import user_bp
    from routes.simulation_routes import simulation_bp
    from routes.tool_routes import tool_bp
    from routes.report_routes import report_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(simulation_bp)
    app.register_blueprint(tool_bp)
    app.register_blueprint(report_bp)

    # Custom Jinja Filters
    @app.template_filter('severity_badge')
    def severity_badge(severity):
        mapping = {
            'Low': 'bg-blue-900/60 text-blue-300 border-blue-500/50',
            'Medium': 'bg-yellow-900/60 text-yellow-300 border-yellow-500/50',
            'High': 'bg-orange-900/60 text-orange-300 border-orange-500/50',
            'Critical': 'bg-rose-900/60 text-rose-300 border-rose-500/50'
        }
        return mapping.get(severity, 'bg-gray-800 text-gray-300 border-gray-600')

    @app.template_filter('rank_badge')
    def rank_badge(rank):
        mapping = {
            'Bronze': 'bg-amber-900/50 text-amber-300 border-amber-600',
            'Silver': 'bg-slate-700/60 text-slate-200 border-slate-400',
            'Gold': 'bg-yellow-900/60 text-yellow-300 border-yellow-400',
            'Platinum': 'bg-cyan-900/60 text-cyan-300 border-cyan-400'
        }
        return mapping.get(rank, 'bg-gray-800 text-gray-300')

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    @app.errorhandler(403)
    def forbidden_access(e):
        return render_template('errors/403.html'), 403

    # Seed Database on First Run
    with app.app_context():
        init_db(app)

    return app

if __name__ == '__main__':
    app = create_app('dev')
    app.run(host='127.0.0.1', port=5000, debug=True)
