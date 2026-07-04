from models import db

class CourseOutcome(db.Model):
    __tablename__ = 'course_outcomes'
    
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    code = db.Column(db.String(10), nullable=False)  # CO1, CO2, etc.
    description = db.Column(db.Text, nullable=False)
    
    # Relationships
    questions = db.relationship('Question', backref='co', lazy='dynamic', cascade='all, delete-orphan')
    
    __table_args__ = (
        db.UniqueConstraint('subject_id', 'code', name='_subject_co_uc'),
    )
    
    def __repr__(self):
        return f'<CourseOutcome {self.code}: {self.description[:30]}...>'
