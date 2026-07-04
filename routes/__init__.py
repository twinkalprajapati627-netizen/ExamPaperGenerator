from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.subject import subject_bp
from routes.chapter import chapter_bp
from routes.co import co_bp
from routes.question import question_bp
from routes.paper import paper_bp
from routes.reports import reports_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(subject_bp)
    app.register_blueprint(chapter_bp)
    app.register_blueprint(co_bp)
    app.register_blueprint(question_bp)
    app.register_blueprint(paper_bp)
    app.register_blueprint(reports_bp)
