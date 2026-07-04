from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models.subject import Subject
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.question import Question
from models.generated_paper import GeneratedPaper

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('auth.login'))

@dashboard_bp.route('/dashboard')
@login_required
def index():
    # Statistics
    stats = {
        'subjects': Subject.query.count(),
        'chapters': Chapter.query.count(),
        'cos': CourseOutcome.query.count(),
        'questions': Question.query.count(),
        'papers': GeneratedPaper.query.count()
    }
    
    # Recent generated papers
    recent_papers = GeneratedPaper.query.order_by(GeneratedPaper.created_at.desc()).limit(5).all()
    
    # Recent subjects
    subjects = Subject.query.limit(5).all()

    return render_template(
        'dashboard.html',
        title='Dashboard',
        stats=stats,
        recent_papers=recent_papers,
        subjects=subjects
    )
