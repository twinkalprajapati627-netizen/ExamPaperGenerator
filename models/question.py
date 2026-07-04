from datetime import datetime
from models import db

class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapters.id', ondelete='CASCADE'), nullable=False)
    co_id = db.Column(db.Integer, db.ForeignKey('course_outcomes.id', ondelete='CASCADE'), nullable=False)
    bloom_id = db.Column(db.Integer, db.ForeignKey('bloom_levels.id'), nullable=False)
    difficulty_id = db.Column(db.Integer, db.ForeignKey('difficulties.id'), nullable=False)
    
    text = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Integer, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Question {self.id} ({self.marks}M): {self.text[:30]}...>'
