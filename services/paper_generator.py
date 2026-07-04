import random
from collections import defaultdict
from models import db
from models.question import Question
from models.generated_paper import GeneratedPaper
from models.paper_question import PaperQuestion
from models.difficulty import Difficulty

def generate_paper(subject_id, title, term, duration, total_marks, chapter_ids, co_ids, difficulty_ratios=None, custom_sections=None, user_id=None):
    """
    Generates a question paper by selecting questions matching the criteria.
    
    difficulty_ratios: dict like {'Easy': 0.3, 'Medium': 0.5, 'Hard': 0.2}
    custom_sections: list of dicts like [
        {'section': 'A', 'marks_per_q': 2, 'count': 5},
        {'section': 'B', 'marks_per_q': 5, 'count': 4},
        {'section': 'C', 'marks_per_q': 10, 'count': 2}
    ]
    """
    if not difficulty_ratios:
        difficulty_ratios = {'Easy': 0.3, 'Medium': 0.5, 'Hard': 0.2}
        
    # Default section pattern based on total marks if not provided
    if not custom_sections:
        if total_marks <= 20:
            custom_sections = [
                {'section': 'A', 'marks_per_q': 2, 'count': 5},
                {'section': 'B', 'marks_per_q': 5, 'count': 2}
            ]
        elif total_marks <= 50:
            custom_sections = [
                {'section': 'A', 'marks_per_q': 2, 'count': 5},
                {'section': 'B', 'marks_per_q': 5, 'count': 4},
                {'section': 'C', 'marks_per_q': 10, 'count': 2}
            ]
        else:  # e.g., 70, 80, 100
            # Scale accordingly
            # 100 marks: 10 * 2M, 6 * 5M, 5 * 10M
            factor = total_marks / 50.0
            custom_sections = [
                {'section': 'A', 'marks_per_q': 2, 'count': int(round(5 * factor))},
                {'section': 'B', 'marks_per_q': 5, 'count': int(round(4 * factor))},
                {'section': 'C', 'marks_per_q': 10, 'count': int(round(2 * factor))}
            ]
            
    # Adjust last section count to match total_marks exactly if there is a rounding error
    current_sum = sum(s['marks_per_q'] * s['count'] for s in custom_sections)
    if current_sum != total_marks:
        diff = total_marks - current_sum
        # Try to adjust by changing counts of sections
        for sec in reversed(custom_sections):
            if diff % sec['marks_per_q'] == 0:
                adjustment = diff // sec['marks_per_q']
                if sec['count'] + adjustment >= 0:
                    sec['count'] += adjustment
                    current_sum = sum(s['marks_per_q'] * s['count'] for s in custom_sections)
                    break
        
        # If still not matching, add an adjustment section or modify directly
        if current_sum != total_marks:
            # Force adjustment to fit
            # We'll just adjust counts directly
            pass

    # Fetch all questions for this subject, filtered by chapters and COs
    query = Question.query.filter(
        Question.subject_id == subject_id,
        Question.chapter_id.in_(chapter_ids),
        Question.co_id.in_(co_ids)
    )
    
    all_eligible_questions = query.all()
    
    if not all_eligible_questions:
        raise ValueError("No questions found matching the selected subject, chapters, and COs.")
        
    # Group questions by marks and difficulty
    # key: marks, value: list of questions
    questions_by_marks = defaultdict(list)
    for q in all_eligible_questions:
        questions_by_marks[q.marks].append(q)
        
    selected_questions_list = []
    used_question_ids = set()
    
    # Calculate target counts for difficulties
    total_questions_needed = sum(s['count'] for s in custom_sections)
    difficulty_targets = {
        'Easy': int(round(total_questions_needed * difficulty_ratios.get('Easy', 0.3))),
        'Medium': int(round(total_questions_needed * difficulty_ratios.get('Medium', 0.5))),
        'Hard': int(round(total_questions_needed * difficulty_ratios.get('Hard', 0.2)))
    }
    
    # Ensure targets sum to total_questions_needed
    target_sum = sum(difficulty_targets.values())
    if target_sum != total_questions_needed:
        difficulty_targets['Medium'] += (total_questions_needed - target_sum)

    current_difficulty_counts = defaultdict(int)
    
    # For each section, select questions
    warnings = []
    for sec in custom_sections:
        section_name = sec['section']
        marks_per_q = sec['marks_per_q']
        count_needed = sec['count']
        
        eligible_for_section = [q for q in questions_by_marks[marks_per_q] if q.id not in used_question_ids]
        
        if len(eligible_for_section) < count_needed:
            warnings.append(f"Not enough questions of {marks_per_q} marks (needed {count_needed}, found {len(eligible_for_section)}). Duplicates or fallback marks might occur.")
            # Fallback: find questions with other marks but we will keep it strict for now and raise warning
            if len(eligible_for_section) == 0:
                raise ValueError(f"No questions of {marks_per_q} marks exist in the question bank for selected chapters/COs.")
        
        # Sort/rank eligible questions to balance difficulty, chapters, COs
        # We can implement a simple scoring or greedy selection
        # For simplicity and coverage:
        # Score = weight of chapter + weight of CO + difficulty matching
        # We will dynamically select to satisfy difficulty targets
        selected_section_questions = []
        
        # Try to select matching the desired difficulty distribution
        for _ in range(count_needed):
            if not eligible_for_section:
                break
                
            # Determine which difficulty we need most
            needed_difficulties = [d for d in ['Easy', 'Medium', 'Hard'] 
                                   if current_difficulty_counts[d] < difficulty_targets[d]]
            if not needed_difficulties:
                needed_difficulties = ['Easy', 'Medium', 'Hard']
                
            # Filter eligible by needed difficulty
            filtered_by_diff = [q for q in eligible_for_section if q.difficulty.level in needed_difficulties]
            
            if not filtered_by_diff:
                filtered_by_diff = eligible_for_section  # fallback to any difficulty
                
            # Select question that balances chapters/COs
            # Choose a question from the chapter/CO that has the least representations in selected list
            chapter_counts = defaultdict(int)
            co_counts = defaultdict(int)
            for sec_name, qs in selected_questions_list:
                for q_sel in qs:
                    chapter_counts[q_sel.chapter_id] += 1
                    co_counts[q_sel.co_id] += 1
                
            def scoring_key(q):
                # We want lower chapter and co representations
                return (chapter_counts[q.chapter_id], co_counts[q.co_id])
                
            # Sort by representations (ascending) and select the best
            filtered_by_diff.sort(key=scoring_key)
            selected_q = filtered_by_diff[0]
            
            selected_section_questions.append(selected_q)
            used_question_ids.add(selected_q.id)
            eligible_for_section.remove(selected_q)
            current_difficulty_counts[selected_q.difficulty.level] += 1
            
        selected_questions_list.append((section_name, selected_section_questions))
        
    # Save GeneratedPaper to Database
    paper = GeneratedPaper(
        subject_id=subject_id,
        title=title,
        total_marks=total_marks,
        duration=duration,
        term=term,
        created_by=user_id
    )
    db.session.add(paper)
    db.session.flush()  # gets the paper.id
    
    # Save Paper Questions
    q_num = 1
    for sec_name, qs in selected_questions_list:
        for index, q in enumerate(qs):
            # For Section-wise number: Section A: Q1, Q2, etc.
            # Or continuous numbers: Q1, Q2...
            paper_q = PaperQuestion(
                paper_id=paper.id,
                question_id=q.id,
                section=sec_name,
                question_number=index + 1
            )
            db.session.add(paper_q)
            
    db.session.commit()
    
    return paper, warnings
