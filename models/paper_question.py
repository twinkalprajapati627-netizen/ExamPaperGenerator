from models import db

class PaperQuestion(db.Model):
    __tablename__ = 'paper_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    paper_id = db.Column(db.Integer, db.ForeignKey('generated_papers.id', ondelete='CASCADE'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id', ondelete='CASCADE'), nullable=False)
    
    # Paper Layout parameters
    section = db.Column(db.String(10), nullable=False, default='A')  # e.g., 'A', 'B', 'C'
    question_number = db.Column(db.Integer, nullable=False)  # 1, 2, 3, etc.
    part = db.Column(db.String(5), nullable=True)  # 'a', 'b', 'c' (for nested questions)
    
    # Relationship to access details of the question
    question = db.relationship('Question')
    
    def __repr__(self):
        return f'<PaperQuestion Paper:{self.paper_id} Q:{self.question_id} Sec:{self.section} Num:{self.question_number}>'
