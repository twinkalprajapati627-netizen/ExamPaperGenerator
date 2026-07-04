from models import db

class Difficulty(db.Model):
    __tablename__ = 'difficulties'
    
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(20), unique=True, nullable=False)  # Easy, Medium, Hard
    description = db.Column(db.String(255), nullable=True)
    
    # Relationships
    questions = db.relationship('Question', backref='difficulty', lazy='dynamic')
    
    def __repr__(self):
        return f'<Difficulty {self.level}>'
