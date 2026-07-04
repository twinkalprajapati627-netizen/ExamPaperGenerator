from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError
from models.subject import Subject

class SubjectForm(FlaskForm):
    code = StringField('Subject Code', validators=[DataRequired(), Length(max=20)])
    name = StringField('Subject Name', validators=[DataRequired(), Length(max=100)])
    department = StringField('Department', validators=[DataRequired(), Length(max=100)])
    submit = SubmitField('Save Subject')
    
    def __init__(self, original_code=None, *args, **kwargs):
        super(SubjectForm, self).__init__(*args, **kwargs)
        self.original_code = original_code
        
    def validate_code(self, code):
        if code.data != self.original_code:
            subject = Subject.query.filter_by(code=code.data).first()
            if subject:
                raise ValidationError('Subject with this code already exists.')
