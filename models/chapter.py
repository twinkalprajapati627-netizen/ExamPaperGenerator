from models import db

class Chapter(db.Model):
    __tablename__ = 'chapters'
    
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    number = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Relationships
    questions = db.relationship('Question', backref='chapter', lazy='dynamic', cascade='all, delete-orphan')
    
    # Compound unique constraint: a subject cannot have duplicate chapter numbers
    __table_args__ = (
        db.UniqueConstraint('subject_id', 'number', name='_subject_chapter_uc'),
    )
    
    def __repr__(self):
        return f'<Chapter {self.number}: {self.name}>'
