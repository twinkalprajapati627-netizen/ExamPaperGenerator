from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, SelectMultipleField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class PaperForm(FlaskForm):
    subject_id = SelectField('Subject', coerce=int, validators=[DataRequired()])
    title = StringField('Paper Title', validators=[DataRequired()])
    term = StringField('Term / Exam Name (e.g., Mid Term, End Semester)', validators=[DataRequired()])
    duration = IntegerField('Duration (minutes)', validators=[DataRequired(), NumberRange(min=1)])
    total_marks = IntegerField('Total Marks', validators=[DataRequired(), NumberRange(min=1)])
    
    # We will populate these choices dynamically or process them on submission
    chapters = SelectMultipleField('Select Chapters', coerce=int)
    course_outcomes = SelectMultipleField('Select Course Outcomes (COs)', coerce=int)
    
    # Simple question distributions
    easy_percent = IntegerField('Easy Questions (%)', default=30, validators=[NumberRange(min=0, max=100)])
    medium_percent = IntegerField('Medium Questions (%)', default=50, validators=[NumberRange(min=0, max=100)])
    hard_percent = IntegerField('Hard Questions (%)', default=20, validators=[NumberRange(min=0, max=100)])
    
    submit = SubmitField('Generate Question Paper')
    
    def validate_percentages(self):
        # We can run validation on submission inside the route to check if sum of percentages equals 100
        return (self.easy_percent.data + self.medium_percent.data + self.hard_percent.data) == 100
