from flask_wtf import FlaskForm
from wtforms import IntegerField, StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length

class ChapterForm(FlaskForm):
    number = IntegerField('Chapter Number', validators=[DataRequired(), NumberRange(min=1)])
    name = StringField('Chapter Name', validators=[DataRequired(), Length(max=150)])
    description = TextAreaField('Description', validators=[Length(max=500)])
    submit = SubmitField('Save Chapter')
