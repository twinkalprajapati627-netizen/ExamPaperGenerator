from models import db

class Subject(db.Model):
    __tablename__ = 'subjects'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    
    # Relationships
    chapters = db.relationship('Chapter', backref='subject', lazy='dynamic', cascade='all, delete-orphan')
    course_outcomes = db.relationship('CourseOutcome', backref='subject', lazy='dynamic', cascade='all, delete-orphan')
    questions = db.relationship('Question', backref='subject', lazy='dynamic', cascade='all, delete-orphan')
    generated_papers = db.relationship('GeneratedPaper', backref='subject', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Subject {self.code} - {self.name}>'
