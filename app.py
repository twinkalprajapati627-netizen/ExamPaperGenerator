import os
from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db
from models.user import User
from models.bloom import BloomLevel
from models.difficulty import Difficulty
from models.subject import Subject
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.question import Question
from routes import register_blueprints

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    config_class.init_app(app)
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
        
    # Register routes
    register_blueprints(app)
    
    # Database Initialization & Seeding
    with app.app_context():
        db.create_all()
        seed_database()
        
    return app

def seed_database():
    """
    Seeds default values for Bloom Levels, Difficulties, and a sample Subject/Question Bank if empty.
    """
    # 1. Seed Bloom's Taxonomy
    blooms = [
        ('Remember', 'Retrieving, recognizing, and recalling relevant knowledge from long-term memory.'),
        ('Understand', 'Constructing meaning from oral, written, and graphic messages.'),
        ('Apply', 'Carrying out or using a procedure in a given situation.'),
        ('Analyze', 'Breaking material into constituent parts, determining how parts relate to one another.'),
        ('Evaluate', 'Making judgments based on criteria and standards.'),
        ('Create', 'Putting elements together to form a coherent or functional whole; reorganizing elements into a new pattern or structure.')
    ]
    for name, desc in blooms:
        if not BloomLevel.query.filter_by(level=name).first():
            db.session.add(BloomLevel(level=name, description=desc))
            
    # 2. Seed Difficulties
    difficulties = [
        ('Easy', 'Simple recall or basic calculations.'),
        ('Medium', 'Conceptual application or multi-step questions.'),
        ('Hard', 'Complex analysis or evaluation.')
    ]
    for name, desc in difficulties:
        if not Difficulty.query.filter_by(level=name).first():
            db.session.add(Difficulty(level=name, description=desc))
            
    db.session.commit()
    
    # 3. Seed Sample Subject and Questions if database is entirely empty of subjects
    if not Subject.query.first():
        # Create Sample Subject
        sub = Subject(code="CS101", name="Introduction to Computer Science", department="Computer Science & Engineering")
        db.session.add(sub)
        db.session.flush()
        
        # Create Chapters
        ch1 = Chapter(subject_id=sub.id, number=1, name="Introduction to Programming & Flowcharts", description="Basics of computers, algorithms, pseudocode and flowcharts.")
        ch2 = Chapter(subject_id=sub.id, number=2, name="Control Statements & Loops", description="If-else branches, switch-case, for loops, while loops.")
        ch3 = Chapter(subject_id=sub.id, number=3, name="Functions & Recursion", description="Defining functions, return values, parameters, recursion basics.")
        db.session.add_all([ch1, ch2, ch3])
        db.session.flush()
        
        # Create Course Outcomes (COs)
        co1 = CourseOutcome(subject_id=sub.id, code="CO1", description="Understand fundamental programming structures and design flowcharts.")
        co2 = CourseOutcome(subject_id=sub.id, code="CO2", description="Apply control flows and iteration statements to solve numerical problems.")
        co3 = CourseOutcome(subject_id=sub.id, code="CO3", description="Modularize computer code using helper functions and implement recursive algorithms.")
        db.session.add_all([co1, co2, co3])
        db.session.flush()
        
        # Lookup helper IDs
        b_rem = BloomLevel.query.filter_by(level='Remember').first().id
        b_und = BloomLevel.query.filter_by(level='Understand').first().id
        b_app = BloomLevel.query.filter_by(level='Apply').first().id
        b_ana = BloomLevel.query.filter_by(level='Analyze').first().id
        
        d_easy = Difficulty.query.filter_by(level='Easy').first().id
        d_med = Difficulty.query.filter_by(level='Medium').first().id
        d_hard = Difficulty.query.filter_by(level='Hard').first().id
        
        # Seed Question Bank
        sample_questions = [
            # Chapter 1 (2 Marks)
            Question(subject_id=sub.id, chapter_id=ch1.id, co_id=co1.id, bloom_id=b_rem, difficulty_id=d_easy, marks=2,
                     text="Define an algorithm and state its core characteristics."),
            Question(subject_id=sub.id, chapter_id=ch1.id, co_id=co1.id, bloom_id=b_rem, difficulty_id=d_easy, marks=2,
                     text="List four standard symbols used in drawing a programming flowchart and draw their shapes."),
            Question(subject_id=sub.id, chapter_id=ch1.id, co_id=co1.id, bloom_id=b_und, difficulty_id=d_easy, marks=2,
                     text="Differentiate between low-level assembly languages and high-level compiler-based languages."),
            # Chapter 1 (5 Marks)
            Question(subject_id=sub.id, chapter_id=ch1.id, co_id=co1.id, bloom_id=b_und, difficulty_id=d_med, marks=5,
                     text="Explain the compilation process of a high-level source code file into machine-executable binary."),
            Question(subject_id=sub.id, chapter_id=ch1.id, co_id=co1.id, bloom_id=b_app, difficulty_id=d_med, marks=5,
                     text="Write a detailed pseudocode and draw a corresponding flowchart to find the greatest of three input numbers."),
            # Chapter 1 (10 Marks)
            Question(subject_id=sub.id, chapter_id=ch1.id, co_id=co1.id, bloom_id=b_ana, difficulty_id=d_hard, marks=10,
                     text="Critically analyze the role of compiler vs. interpreter execution. Discuss memory constraints, speed of development, and execution performance with relevant examples."),
            
            # Chapter 2 (2 Marks)
            Question(subject_id=sub.id, chapter_id=ch2.id, co_id=co2.id, bloom_id=b_rem, difficulty_id=d_easy, marks=2,
                     text="What is the difference between a pre-test loop (e.g. while) and a post-test loop (e.g. do-while)?"),
            Question(subject_id=sub.id, chapter_id=ch2.id, co_id=co2.id, bloom_id=b_und, difficulty_id=d_easy, marks=2,
                     text="Explain the purpose of the 'break' and 'continue' statements inside an iteration loop."),
            Question(subject_id=sub.id, chapter_id=ch2.id, co_id=co2.id, bloom_id=b_app, difficulty_id=d_med, marks=2,
                     text="Write a snippet of code that iterates through integers 1 to 10 and prints only even numbers."),
            # Chapter 2 (5 Marks)
            Question(subject_id=sub.id, chapter_id=ch2.id, co_id=co2.id, bloom_id=b_app, difficulty_id=d_med, marks=5,
                     text="Write a programming code loop to check whether a given input number is a prime number."),
            Question(subject_id=sub.id, chapter_id=ch2.id, co_id=co2.id, bloom_id=b_app, difficulty_id=d_med, marks=5,
                     text="Create a program to print the first N numbers of the Fibonacci Sequence using a loop iteration structure."),
            # Chapter 2 (10 Marks)
            Question(subject_id=sub.id, chapter_id=ch2.id, co_id=co2.id, bloom_id=b_ana, difficulty_id=d_hard, marks=10,
                     text="Develop a complete menu-driven calculator program that accepts float inputs and carries out arithmetic calculations based on user input loops, returning error prompts if dividing by zero."),

            # Chapter 3 (2 Marks)
            Question(subject_id=sub.id, chapter_id=ch3.id, co_id=co3.id, bloom_id=b_rem, difficulty_id=d_easy, marks=2,
                     text="What is a function prototype or signature and why is it important in programming?"),
            Question(subject_id=sub.id, chapter_id=ch3.id, co_id=co3.id, bloom_id=b_und, difficulty_id=d_easy, marks=2,
                     text="Explain the concept of variable scope: local variables vs. global variables."),
            Question(subject_id=sub.id, chapter_id=ch3.id, co_id=co3.id, bloom_id=b_rem, difficulty_id=d_easy, marks=2,
                     text="Define recursion and state the two essential components required to prevent infinite loops."),
            # Chapter 3 (5 Marks)
            Question(subject_id=sub.id, chapter_id=ch3.id, co_id=co3.id, bloom_id=b_app, difficulty_id=d_med, marks=5,
                     text="Write a recursive function to compute the factorial of an integer N. Explain its memory execution tree."),
            Question(subject_id=sub.id, chapter_id=ch3.id, co_id=co3.id, bloom_id=b_app, difficulty_id=d_med, marks=5,
                     text="Write a helper function to calculate the power of a number (X raised to Y) using recursion."),
            # Chapter 3 (10 Marks)
            Question(subject_id=sub.id, chapter_id=ch3.id, co_id=co3.id, bloom_id=b_ana, difficulty_id=d_hard, marks=10,
                     text="Compare recursive algorithms against iterative solutions. Detail the stack frame overhead, memory complexity, and compile time benefits of both approaches using the Tower of Hanoi problem as an illustrative example.")
        ]
        db.session.add_all(sample_questions)
        db.session.commit()

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
