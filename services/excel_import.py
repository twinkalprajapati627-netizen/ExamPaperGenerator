import openpyxl
from models import db
from models.question import Question
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.bloom import BloomLevel
from models.difficulty import Difficulty

def import_questions_from_excel(file_path, subject_id, user_id=None):
    """
    Imports questions from an Excel sheet.
    The Excel sheet must have columns:
    Question Text | Marks | Chapter Number | CO Code | Bloom Level | Difficulty
    """
    wb = openpyxl.load_workbook(file_path, read_only=True)
    sheet = wb.active
    
    headers = [cell.value for cell in sheet[1]]
    expected_headers = ['Question Text', 'Marks', 'Chapter Number', 'CO Code', 'Bloom Level', 'Difficulty']
    
    # Check headers (case-insensitive and whitespace trimmed)
    headers_clean = [str(h).strip().lower() for h in headers if h is not None]
    for exp in expected_headers:
        if exp.lower() not in headers_clean:
            raise ValueError(f"Missing required column in Excel: '{exp}'")
            
    # Create mapping of header index
    header_map = {}
    for idx, h in enumerate(headers):
        if h:
            header_map[str(h).strip().lower()] = idx
            
    questions_added = 0
    errors = []
    
    # Cache lookup tables to reduce database queries
    bloom_cache = {b.level.lower(): b.id for b in BloomLevel.query.all()}
    difficulty_cache = {d.level.lower(): d.id for d in Difficulty.query.all()}
    
    # Cache chapters and COs for the subject
    chapter_cache = {c.number: c.id for c in Chapter.query.filter_by(subject_id=subject_id).all()}
    co_cache = {co.code.lower(): co.id for co in CourseOutcome.query.filter_by(subject_id=subject_id).all()}

    # Iterate rows starting from row 2
    row_num = 1
    for row in sheet.iter_rows(min_row=2, values_only=True):
        row_num += 1
        # Skip empty rows
        if not any(row):
            continue
            
        try:
            q_text = row[header_map['question text']]
            marks_val = row[header_map['marks']]
            chapter_num = row[header_map['chapter number']]
            co_code_val = row[header_map['co code']]
            bloom_val = row[header_map['bloom level']]
            diff_val = row[header_map['difficulty']]
            
            if not q_text or not marks_val or not chapter_num or not co_code_val or not bloom_val or not diff_val:
                raise ValueError("Row contains empty required values.")

            # Validate marks
            try:
                marks = int(marks_val)
                if marks <= 0:
                    raise ValueError()
            except ValueError:
                raise ValueError(f"Marks must be a positive integer, got: {marks_val}")

            # Validate chapter (find or auto-create)
            try:
                ch_num = int(chapter_num)
            except ValueError:
                raise ValueError(f"Chapter number must be an integer, got: {chapter_num}")
                
            if ch_num not in chapter_cache:
                # Auto-create chapter
                new_ch = Chapter(subject_id=subject_id, number=ch_num, name=f"Chapter {ch_num}")
                db.session.add(new_ch)
                db.session.flush()
                chapter_cache[ch_num] = new_ch.id
            chapter_id = chapter_cache[ch_num]

            # Validate Course Outcome (find or auto-create)
            co_code = str(co_code_val).strip()
            co_key = co_code.lower()
            if co_key not in co_cache:
                # Auto-create Course Outcome
                new_co = CourseOutcome(subject_id=subject_id, code=co_code, description=f"Course Outcome {co_code}")
                db.session.add(new_co)
                db.session.flush()
                co_cache[co_key] = new_co.id
            co_id = co_cache[co_key]

            # Validate Bloom Level
            b_level = str(bloom_val).strip().lower()
            if b_level not in bloom_cache:
                # Find partial match
                matching_id = None
                for name, bid in bloom_cache.items():
                    if name in b_level or b_level in name:
                        matching_id = bid
                        break
                if not matching_id:
                    raise ValueError(f"Invalid Bloom's Level: {bloom_val}. Choose from Remember, Understand, Apply, Analyze, Evaluate, Create.")
                bloom_id = matching_id
            else:
                bloom_id = bloom_cache[b_level]

            # Validate Difficulty
            d_level = str(diff_val).strip().lower()
            if d_level not in difficulty_cache:
                matching_id = None
                for name, did in difficulty_cache.items():
                    if name in d_level or d_level in name:
                        matching_id = did
                        break
                if not matching_id:
                    raise ValueError(f"Invalid Difficulty level: {diff_val}. Choose from Easy, Medium, Hard.")
                difficulty_id = matching_id
            else:
                difficulty_id = difficulty_cache[d_level]

            # Create and add question
            q = Question(
                subject_id=subject_id,
                chapter_id=chapter_id,
                co_id=co_id,
                bloom_id=bloom_id,
                difficulty_id=difficulty_id,
                text=str(q_text).strip(),
                marks=marks,
                created_by=user_id
            )
            db.session.add(q)
            questions_added += 1

        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")
            
    if errors and questions_added == 0:
        db.session.rollback()
        raise ValueError("; ".join(errors[:5])) # return first few errors
        
    db.session.commit()
    return questions_added, errors
