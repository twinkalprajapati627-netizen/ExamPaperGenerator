from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db
from models.subject import Subject
from models.chapter import Chapter
from forms.chapter_form import ChapterForm

chapter_bp = Blueprint('chapter', __name__)

@chapter_bp.route('/subjects/<int:subject_id>/chapters')
@login_required
def index(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    chapters = subject.chapters.order_by(Chapter.number).all()
    return render_template('chapter/index.html', title=f'Chapters - {subject.name}', subject=subject, chapters=chapters)

@chapter_bp.route('/subjects/<int:subject_id>/chapters/new', methods=['GET', 'POST'])
@login_required
def new(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    form = ChapterForm()
    if form.validate_on_submit():
        # Check if chapter number already exists for this subject
        existing = Chapter.query.filter_by(subject_id=subject_id, number=form.number.data).first()
        if existing:
            form.number.errors.append('Chapter number already exists for this subject.')
        else:
            chapter = Chapter(
                subject_id=subject_id,
                number=form.number.data,
                name=form.name.data,
                description=form.description.data
            )
            db.session.add(chapter)
            db.session.commit()
            flash('Chapter added successfully!', 'success')
            return redirect(url_for('chapter.index', subject_id=subject_id))
    return render_template('chapter/form.html', title='New Chapter', form=form, subject=subject)

@chapter_bp.route('/chapters/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    chapter = Chapter.query.get_or_404(id)
    subject = chapter.subject
    form = ChapterForm()
    if form.validate_on_submit():
        # Check if chapter number already exists (excluding current chapter)
        existing = Chapter.query.filter(
            Chapter.subject_id == subject.id,
            Chapter.number == form.number.data,
            Chapter.id != id
        ).first()
        if existing:
            form.number.errors.append('Chapter number already exists for this subject.')
        else:
            chapter.number = form.number.data
            chapter.name = form.name.data
            chapter.description = form.description.data
            db.session.commit()
            flash('Chapter updated successfully!', 'success')
            return redirect(url_for('chapter.index', subject_id=subject.id))
    elif request.method == 'GET':
        form.number.data = chapter.number
        form.name.data = chapter.name
        form.description.data = chapter.description
    return render_template('chapter/form.html', title='Edit Chapter', form=form, subject=subject, chapter=chapter)

@chapter_bp.route('/chapters/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    chapter = Chapter.query.get_or_404(id)
    subject_id = chapter.subject_id
    db.session.delete(chapter)
    db.session.commit()
    flash('Chapter deleted successfully!', 'success')
    return redirect(url_for('chapter.index', subject_id=subject_id))
