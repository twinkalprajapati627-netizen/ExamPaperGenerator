from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db
from models.subject import Subject
from models.course_outcome import CourseOutcome
from forms.co_form import CourseOutcomeForm

co_bp = Blueprint('co', __name__)

@co_bp.route('/subjects/<int:subject_id>/cos')
@login_required
def index(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    cos = subject.course_outcomes.order_by(CourseOutcome.code).all()
    return render_template('co/index.html', title=f'Course Outcomes - {subject.name}', subject=subject, cos=cos)

@co_bp.route('/subjects/<int:subject_id>/cos/new', methods=['GET', 'POST'])
@login_required
def new(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    form = CourseOutcomeForm()
    if form.validate_on_submit():
        # Check unique constraint
        existing = CourseOutcome.query.filter_by(subject_id=subject_id, code=form.code.data.upper()).first()
        if existing:
            form.code.errors.append('CO code already exists for this subject.')
        else:
            co = CourseOutcome(
                subject_id=subject_id,
                code=form.code.data.upper(),
                description=form.description.data
            )
            db.session.add(co)
            db.session.commit()
            flash('Course Outcome added successfully!', 'success')
            return redirect(url_for('co.index', subject_id=subject_id))
    return render_template('co/form.html', title='New Course Outcome', form=form, subject=subject)

@co_bp.route('/cos/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    co = CourseOutcome.query.get_or_404(id)
    subject = co.subject
    form = CourseOutcomeForm()
    if form.validate_on_submit():
        # Check unique constraint excluding current CO
        existing = CourseOutcome.query.filter(
            CourseOutcome.subject_id == subject.id,
            CourseOutcome.code == form.code.data.upper(),
            CourseOutcome.id != id
        ).first()
        if existing:
            form.code.errors.append('CO code already exists for this subject.')
        else:
            co.code = form.code.data.upper()
            co.description = form.description.data
            db.session.commit()
            flash('Course Outcome updated successfully!', 'success')
            return redirect(url_for('co.index', subject_id=subject.id))
    elif request.method == 'GET':
        form.code.data = co.code
        form.description.data = co.description
    return render_template('co/form.html', title='Edit Course Outcome', form=form, subject=subject, co=co)

@co_bp.route('/cos/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    co = CourseOutcome.query.get_or_404(id)
    subject_id = co.subject_id
    db.session.delete(co)
    db.session.commit()
    flash('Course Outcome deleted successfully!', 'success')
    return redirect(url_for('co.index', subject_id=subject_id))
