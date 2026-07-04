from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db
from models.subject import Subject
from forms.subject_form import SubjectForm

subject_bp = Blueprint('subject', __name__)

@subject_bp.route('/subjects')
@login_required
def index():
    subjects = Subject.query.all()
    return render_template('subject/index.html', title='Manage Subjects', subjects=subjects)

@subject_bp.route('/subjects/new', methods=['GET', 'POST'])
@login_required
def new():
    form = SubjectForm()
    if form.validate_on_submit():
        subject = Subject(
            code=form.code.data.upper(),
            name=form.name.data,
            department=form.department.data
        )
        db.session.add(subject)
        db.session.commit()
        flash('Subject added successfully!', 'success')
        return redirect(url_for('subject.index'))
    return render_template('subject/form.html', title='New Subject', form=form)

@subject_bp.route('/subjects/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    subject = Subject.query.get_or_404(id)
    form = SubjectForm(original_code=subject.code)
    if form.validate_on_submit():
        subject.code = form.code.data.upper()
        subject.name = form.name.data
        subject.department = form.department.data
        db.session.commit()
        flash('Subject updated successfully!', 'success')
        return redirect(url_for('subject.index'))
    elif request.method == 'GET':
        form.code.data = subject.code
        form.name.data = subject.name
        form.department.data = subject.department
    return render_template('subject/form.html', title='Edit Subject', form=form, subject=subject)

@subject_bp.route('/subjects/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    subject = Subject.query.get_or_404(id)
    db.session.delete(subject)
    db.session.commit()
    flash('Subject deleted successfully!', 'success')
    return redirect(url_for('subject.index'))
