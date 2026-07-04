from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length

class CourseOutcomeForm(FlaskForm):
    code = StringField('CO Code (e.g., CO1)', validators=[DataRequired(), Length(max=10)])
    description = TextAreaField('Description', validators=[DataRequired()])
    submit = SubmitField('Save Course Outcome')
