from models import db

class BloomLevel(db.Model):
    __tablename__ = 'bloom_levels'
    
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(20), unique=True, nullable=False)  # Remember, Understand, Apply, etc.
    description = db.Column(db.String(255), nullable=True)
    
    # Relationships
    questions = db.relationship('Question', backref='bloom', lazy='dynamic')
    
    def __repr__(self):
        return f'<BloomLevel {self.level}>'
