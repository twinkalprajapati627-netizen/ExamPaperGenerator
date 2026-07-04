from datetime import datetime
from models import db

class GeneratedPaper(db.Model):
    __tablename__ = 'generated_papers'
    
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)
    duration = db.Column(db.Integer, nullable=False)  # in minutes
    term = db.Column(db.String(50), nullable=True)  # e.g., "Mid Term 1", "End Semester Exam"
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    paper_questions = db.relationship('PaperQuestion', backref='paper', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<GeneratedPaper {self.title} - Subject {self.subject_id}>'
