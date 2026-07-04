from flask_wtf import FlaskForm
from wtforms import TextAreaField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class QuestionForm(FlaskForm):
    chapter_id = SelectField('Chapter', coerce=int, validators=[DataRequired()])
    co_id = SelectField('Course Outcome (CO)', coerce=int, validators=[DataRequired()])
    bloom_id = SelectField('Bloom\'s Level', coerce=int, validators=[DataRequired()])
    difficulty_id = SelectField('Difficulty Level', coerce=int, validators=[DataRequired()])
    text = TextAreaField('Question Text', validators=[DataRequired()])
    marks = IntegerField('Marks', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Save Question')
