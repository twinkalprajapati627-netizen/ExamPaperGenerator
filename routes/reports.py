from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required
from models import db
from models.subject import Subject
from models.question import Question
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.bloom import BloomLevel
from models.difficulty import Difficulty
from collections import Counter

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/reports')
@login_required
def index():
    subjects = Subject.query.all()
    selected_subject_id = request.args.get('subject_id', type=int)
    
    if not selected_subject_id and subjects:
        selected_subject_id = subjects[0].id
        
    subject = None
    if selected_subject_id:
        subject = Subject.query.get(selected_subject_id)
        
    return render_template(
        'reports/index.html',
        title='Analytics & Reports',
        subjects=subjects,
        selected_subject=subject
    )

@reports_bp.route('/api/reports/<int:subject_id>/data')
@login_required
def get_report_data(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    questions = subject.questions.all()
    
    # 1. Questions per Chapter
    chapters = subject.chapters.order_by(Chapter.number).all()
    chapter_labels = [f"Ch {c.number}" for c in chapters]
    chapter_counts = [Question.query.filter_by(subject_id=subject_id, chapter_id=c.id).count() for c in chapters]
    
    # 2. Questions per CO
    cos = subject.course_outcomes.order_by(CourseOutcome.code).all()
    co_labels = [co.code for co in cos]
    co_counts = [Question.query.filter_by(subject_id=subject_id, co_id=co.id).count() for co in cos]
    
    # 3. Questions per Bloom Level
    bloom_levels = BloomLevel.query.all()
    bloom_labels = [b.level for b in bloom_levels]
    bloom_counts = [Question.query.filter_by(subject_id=subject_id, bloom_id=b.id).count() for b in bloom_levels]
    
    # 4. Questions per Difficulty
    difficulties = Difficulty.query.all()
    diff_labels = [d.level for d in difficulties]
    diff_counts = [Question.query.filter_by(subject_id=subject_id, difficulty_id=d.id).count() for d in difficulties]
    
    return jsonify({
        'chapter': {
            'labels': chapter_labels,
            'values': chapter_counts
        },
        'co': {
            'labels': co_labels,
            'values': co_counts
        },
        'bloom': {
            'labels': bloom_labels,
            'values': bloom_counts
        },
        'difficulty': {
            'labels': diff_labels,
            'values': diff_counts
        }
    })
