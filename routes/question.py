import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.subject import Subject
from models.question import Question
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.bloom import BloomLevel
from models.difficulty import Difficulty
from forms.question_form import QuestionForm
from services.excel_import import import_questions_from_excel
from services.excel_export import export_question_bank_to_excel
from config import Config

question_bp = Blueprint('question', __name__)

@question_bp.route('/subjects/<int:subject_id>/questions')
@login_required
def index(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    questions = subject.questions.all()
    return render_template('question/index.html', title=f'Question Bank - {subject.name}', subject=subject, questions=questions)

@question_bp.route('/subjects/<int:subject_id>/questions/new', methods=['GET', 'POST'])
@login_required
def new(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    form = QuestionForm()
    
    # Dynamically populate choice fields
    form.chapter_id.choices = [(c.id, f"Chapter {c.number}: {c.name}") for c in subject.chapters.order_by(Chapter.number).all()]
    form.co_id.choices = [(co.id, f"{co.code}: {co.description[:50]}...") for co in subject.course_outcomes.order_by(CourseOutcome.code).all()]
    form.bloom_id.choices = [(b.id, b.level) for b in BloomLevel.query.all()]
    form.difficulty_id.choices = [(d.id, d.level) for d in Difficulty.query.all()]
    
    if not form.chapter_id.choices:
        flash('Please add at least one chapter to the subject first.', 'warning')
        return redirect(url_for('chapter.index', subject_id=subject_id))
    if not form.co_id.choices:
        flash('Please add at least one Course Outcome (CO) to the subject first.', 'warning')
        return redirect(url_for('co.index', subject_id=subject_id))

    if form.validate_on_submit():
        question = Question(
            subject_id=subject_id,
            chapter_id=form.chapter_id.data,
            co_id=form.co_id.data,
            bloom_id=form.bloom_id.data,
            difficulty_id=form.difficulty_id.data,
            text=form.text.data,
            marks=form.marks.data,
            created_by=current_user.id
        )
        db.session.add(question)
        db.session.commit()
        flash('Question added to database!', 'success')
        return redirect(url_for('question.index', subject_id=subject_id))
        
    return render_template('question/form.html', title='New Question', form=form, subject=subject)

@question_bp.route('/questions/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    question = Question.query.get_or_404(id)
    subject = question.subject
    form = QuestionForm()
    
    # Populate choice fields
    form.chapter_id.choices = [(c.id, f"Chapter {c.number}: {c.name}") for c in subject.chapters.order_by(Chapter.number).all()]
    form.co_id.choices = [(co.id, f"{co.code}: {co.description[:50]}...") for co in subject.course_outcomes.order_by(CourseOutcome.code).all()]
    form.bloom_id.choices = [(b.id, b.level) for b in BloomLevel.query.all()]
    form.difficulty_id.choices = [(d.id, d.level) for d in Difficulty.query.all()]
    
    if form.validate_on_submit():
        question.chapter_id = form.chapter_id.data
        question.co_id = form.co_id.data
        question.bloom_id = form.bloom_id.data
        question.difficulty_id = form.difficulty_id.data
        question.text = form.text.data
        question.marks = form.marks.data
        db.session.commit()
        flash('Question updated successfully!', 'success')
        return redirect(url_for('question.index', subject_id=subject.id))
    elif request.method == 'GET':
        form.chapter_id.data = question.chapter_id
        form.co_id.data = question.co_id
        form.bloom_id.data = question.bloom_id
        form.difficulty_id.data = question.difficulty_id
        form.text.data = question.text
        form.marks.data = question.marks
        
    return render_template('question/form.html', title='Edit Question', form=form, subject=subject, question=question)

@question_bp.route('/questions/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    question = Question.query.get_or_404(id)
    subject_id = question.subject_id
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'success')
    return redirect(url_for('question.index', subject_id=subject_id))

@question_bp.route('/subjects/<int:subject_id>/questions/import', methods=['POST'])
@login_required
def import_excel(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if 'excel_file' not in request.files:
        flash('No file part', 'danger')
        return redirect(url_for('question.index', subject_id=subject_id))
        
    file = request.files['excel_file']
    if file.filename == '':
        flash('No selected file', 'danger')
        return redirect(url_for('question.index', subject_id=subject_id))
        
    if file and file.filename.endswith('.xlsx'):
        filename = secure_filename(file.filename)
        temp_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(temp_path)
        
        try:
            added, errors = import_questions_from_excel(temp_path, subject_id, current_user.id)
            if added > 0:
                flash(f"Successfully imported {added} questions!", "success")
            if errors:
                flash(f"Warning: {len(errors)} issues occurred during import:\n" + "\n".join(errors[:5]), "warning")
        except Exception as e:
            flash(f"Error parsing excel sheet: {str(e)}", "danger")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    else:
        flash('Please upload a valid Microsoft Excel (.xlsx) file.', 'danger')
        
    return redirect(url_for('question.index', subject_id=subject_id))

@question_bp.route('/subjects/<int:subject_id>/questions/export')
@login_required
def export_excel(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    questions = subject.questions.all()
    
    filename = f"{subject.code}_questions.xlsx"
    filepath = os.path.join(Config.EXPORT_EXCEL_FOLDER, filename)
    
    export_question_bank_to_excel(questions, filepath)
    
    return send_file(filepath, as_attachment=True, download_name=filename)
