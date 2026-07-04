import unittest
from app import create_app
from models import db
from models.bloom import BloomLevel
from models.difficulty import Difficulty
from models.subject import Subject
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.question import Question
from services.paper_generator import generate_paper

class TestingConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'testing_key'
    UPLOAD_FOLDER = '/tmp'
    EXPORT_PDF_FOLDER = '/tmp'
    EXPORT_EXCEL_FOLDER = '/tmp'
    EXPORT_WORD_FOLDER = '/tmp'
    LOG_FOLDER = '/tmp'
    GEMINI_API_KEY = ''
    @staticmethod
    def init_app(app):
        pass

class TestPaperGeneration(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Fetch pre-seeded Bloom Levels and Difficulties
        self.b_rem = BloomLevel.query.filter_by(level='Remember').first()
        self.b_und = BloomLevel.query.filter_by(level='Understand').first()
        
        self.d_easy = Difficulty.query.filter_by(level='Easy').first()
        self.d_med = Difficulty.query.filter_by(level='Medium').first()
        
        # Create a Subject
        self.subject = Subject(code='CS201', name='Data Structures', department='CSE')
        db.session.add(self.subject)
        db.session.commit()
        
        # Create Chapters
        self.ch1 = Chapter(subject_id=self.subject.id, number=1, name='Arrays')
        self.ch2 = Chapter(subject_id=self.subject.id, number=2, name='Linked Lists')
        db.session.add_all([self.ch1, self.ch2])
        db.session.commit()
        
        # Create COs
        self.co1 = CourseOutcome(subject_id=self.subject.id, code='CO1', description='Apply arrays')
        db.session.add(self.co1)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_paper_generator_exact_selection(self):
        # Add questions: 5 questions of 2 marks, 2 questions of 5 marks
        # (Chapter 1, CO 1, Remember, Easy)
        for i in range(5):
            q = Question(
                subject_id=self.subject.id,
                chapter_id=self.ch1.id,
                co_id=self.co1.id,
                bloom_id=self.b_rem.id,
                difficulty_id=self.d_easy.id,
                text=f"Question 2M number {i}",
                marks=2
            )
            db.session.add(q)
            
        for i in range(3):
            q = Question(
                subject_id=self.subject.id,
                chapter_id=self.ch2.id,
                co_id=self.co1.id,
                bloom_id=self.b_und.id,
                difficulty_id=self.d_med.id,
                text=f"Question 5M number {i}",
                marks=5
            )
            db.session.add(q)
            
        db.session.commit()
        
        # Attempt to generate a paper of 20 marks: 5 x 2M and 2 x 5M
        custom_sections = [
            {'section': 'A', 'marks_per_q': 2, 'count': 5},
            {'section': 'B', 'marks_per_q': 5, 'count': 2}
        ]
        
        paper, warnings = generate_paper(
            subject_id=self.subject.id,
            title='Midterm Exam',
            term='Midterm',
            duration=60,
            total_marks=20,
            chapter_ids=[self.ch1.id, self.ch2.id],
            co_ids=[self.co1.id],
            custom_sections=custom_sections
        )
        
        self.assertEqual(paper.total_marks, 20)
        self.assertEqual(paper.paper_questions.count(), 7) # 5 + 2 = 7 questions
        
        # Verify no duplicate questions
        q_ids = [pq.question_id for pq in paper.paper_questions.all()]
        self.assertEqual(len(q_ids), len(set(q_ids)))

if __name__ == '__main__':
    unittest.main()
