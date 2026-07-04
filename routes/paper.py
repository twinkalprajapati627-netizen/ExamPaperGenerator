import os
import json
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_required, current_user
import google.generativeai as genai
from models import db
from models.subject import Subject
from models.chapter import Chapter
from models.course_outcome import CourseOutcome
from models.generated_paper import GeneratedPaper
from models.paper_question import PaperQuestion
from models.question import Question
from forms.paper_form import PaperForm
from services.paper_generator import generate_paper
from services.pdf_generator import generate_paper_pdf
from services.excel_export import export_paper_to_excel
from config import Config

paper_bp = Blueprint('paper', __name__)

@paper_bp.route('/papers')
@login_required
def index():
    papers = GeneratedPaper.query.order_by(GeneratedPaper.created_at.desc()).all()
    return render_template('paper/index.html', title='Generated Papers', papers=papers)

@paper_bp.route('/papers/new', methods=['GET', 'POST'])
@login_required
def new():
    form = PaperForm()
    
    # Dynamically populate subjects
    subjects = Subject.query.all()
    form.subject_id.choices = [(s.id, f"{s.code} - {s.name}") for s in subjects]
    
    if not form.subject_id.choices:
        flash('Please add a Subject and some questions before generating papers.', 'warning')
        return redirect(url_for('subject.index'))
        
    if request.method == 'POST':
        # Re-populate dynamic lists from request so validation passes
        subj_id = int(request.form.get('subject_id', 0))
        subject = Subject.query.get(subj_id)
        if subject:
            form.chapters.choices = [(c.id, f"Chapter {c.number}") for c in subject.chapters.all()]
            form.course_outcomes.choices = [(co.id, co.code) for co in subject.course_outcomes.all()]
        
        if form.validate_on_submit():
            if not form.validate_percentages():
                flash('Difficulty percentages must sum to 100%.', 'danger')
            else:
                try:
                    difficulty_ratios = {
                        'Easy': form.easy_percent.data / 100.0,
                        'Medium': form.medium_percent.data / 100.0,
                        'Hard': form.hard_percent.data / 100.0
                    }
                    
                    paper, warnings = generate_paper(
                        subject_id=form.subject_id.data,
                        title=form.title.data,
                        term=form.term.data,
                        duration=form.duration.data,
                        total_marks=form.total_marks.data,
                        chapter_ids=form.chapters.data,
                        co_ids=form.course_outcomes.data,
                        difficulty_ratios=difficulty_ratios,
                        user_id=current_user.id
                    )
                    
                    if warnings:
                        flash('Paper generated with warnings: ' + ' '.join(warnings), 'warning')
                    else:
                        flash('Question paper generated successfully!', 'success')
                        
                    return redirect(url_for('paper.view', id=paper.id))
                except Exception as e:
                    flash(f'Generation error: {str(e)}', 'danger')
                    
    return render_template('paper/form.html', title='Generate Paper', form=form)

@paper_bp.route('/papers/<int:id>')
@login_required
def view(id):
    paper = GeneratedPaper.query.get_or_404(id)
    paper_qs = paper.paper_questions.order_by(PaperQuestion.section, PaperQuestion.question_number).all()
    
    sections = {}
    for pq in paper_qs:
        if pq.section not in sections:
            sections[pq.section] = []
        sections[pq.section].append(pq)
        
    return render_template('paper/view.html', title=paper.title, paper=paper, sections=sections)

@paper_bp.route('/papers/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    paper = GeneratedPaper.query.get_or_404(id)
    db.session.delete(paper)
    db.session.commit()
    flash('Question paper deleted successfully!', 'success')
    return redirect(url_for('paper.index'))

@paper_bp.route('/papers/<int:id>/pdf')
@login_required
def export_pdf(id):
    paper = GeneratedPaper.query.get_or_404(id)
    filename = f"Paper_{paper.id}.pdf"
    filepath = os.path.join(Config.EXPORT_PDF_FOLDER, filename)
    
    generate_paper_pdf(paper, filepath)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

@paper_bp.route('/papers/<int:id>/excel')
@login_required
def export_excel(id):
    paper = GeneratedPaper.query.get_or_404(id)
    filename = f"Paper_{paper.id}.xlsx"
    filepath = os.path.join(Config.EXPORT_EXCEL_FOLDER, filename)
    
    export_paper_to_excel(paper, filepath)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

# ----------------- CHATBOT ROUTING & API -----------------

@paper_bp.route('/chatbot')
@login_required
def chatbot_view():
    subjects = Subject.query.all()
    subjects_data = [{'id': s.id, 'code': s.code, 'name': s.name} for s in subjects]
    return render_template('chatbot.html', title='AI Paper Generator Chatbot', subjects=subjects_data)

# Endpoint for loading subject details (chapters and COs) dynamically via AJAX
@paper_bp.route('/api/subjects/<int:id>/details')
@login_required
def get_subject_details(id):
    subject = Subject.query.get_or_404(id)
    chapters = [{'id': c.id, 'number': c.number, 'name': c.name} for c in subject.chapters.order_by(Chapter.number).all()]
    cos = [{'id': co.id, 'code': co.code, 'description': co.description} for co in subject.course_outcomes.order_by(CourseOutcome.code).all()]
    return jsonify({
        'chapters': chapters,
        'cos': cos
    })

@paper_bp.route('/api/chat', methods=['POST'])
@login_required
def chat():
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    session_state = data.get('state', {})  # Stores chatbot context state: e.g. current step, subject_id, etc.
    
    if not message:
        return jsonify({'message': "Please type a message.", 'state': session_state})

    # 1. CHECK GEMINI API
    if Config.GEMINI_API_KEY:
        try:
            genai.configure(api_key=Config.GEMINI_API_KEY)
            
            # Fetch context info to provide to LLM context
            all_subjects = Subject.query.all()
            subjects_list = [f"Code: {s.code}, Name: {s.name}, ID: {s.id}" for s in all_subjects]
            
            # Formulate prompt for system parsing
            system_prompt = f"""
You are the assistant for an AI Question Paper Generator.
Available subjects in database: {', '.join(subjects_list)}.
Your goal is to parse user requests to generate a question paper.
To generate a paper, we need:
- subject_id (int)
- title (string)
- term (string, e.g. 'Mid Sem', 'Final Exam')
- duration (int, in minutes)
- total_marks (int)
- chapter_ids (list of ints)
- co_ids (list of ints)

If the user does not specify a field or you need database details, ask the user.
If they specify a subject name or code, look it up in the database list provided above.

Return a JSON object containing:
- "reply": The natural language reply to show to the user.
- "action": "generate" or "ask" or "list_subjects".
- "params": The parsed parameters if action is "generate". "params" must have:
    - "subject_id"
    - "title"
    - "term"
    - "duration"
    - "total_marks"
    - "chapter_ids"
    - "co_ids"

Make sure your response contains EXACTLY a JSON codeblock format. For example:
```json
{{
  "reply": "Generating your paper now...",
  "action": "generate",
  "params": {{
     "subject_id": 1,
     "title": "DBMS Final Exam",
     "term": "Final Exam",
     "duration": 120,
     "total_marks": 50,
     "chapter_ids": [1, 2],
     "co_ids": [1, 2]
  }}
}}
```
"""
            # Call Gemini
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            # We can include chat history if stored in session_state, but for simplicity:
            full_prompt = f"{system_prompt}\nUser state context: {json.dumps(session_state)}\nUser Message: {message}"
            response = model.generate_content(full_prompt)
            
            # Parse response json
            text = response.text
            # Extract JSON block
            if "```json" in text:
                json_str = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                json_str = text.split("```")[1].split("```")[0].strip()
            else:
                json_str = text.strip()
                
            res_data = json.loads(json_str)
            
            # If Gemini returned "generate", we validate parameters and try executing
            if res_data.get('action') == 'generate':
                params = res_data.get('params', {})
                # Execute generation
                paper, warnings = generate_paper(
                    subject_id=params['subject_id'],
                    title=params['title'],
                    term=params['term'],
                    duration=params['duration'],
                    total_marks=params['total_marks'],
                    chapter_ids=params['chapter_ids'],
                    co_ids=params['co_ids'],
                    user_id=current_user.id
                )
                
                msg = f"Excellent! I have generated the question paper <b>\"{paper.title}\"</b> successfully."
                if warnings:
                    msg += f" Note: {warnings[0]}"
                return jsonify({
                    'message': msg,
                    'action': 'generated',
                    'paper_id': paper.id,
                    'state': {} # clear state
                })
                
            return jsonify({
                'message': res_data.get('reply'),
                'state': session_state # let Gemini maintain it indirectly or return updated state
            })
            
        except Exception as e:
            # If Gemini fails (e.g. incorrect API key, rate limit, parsing error), fallback to rule-based parser
            pass

    # 2. RULE-BASED FALLBACK CONVERSATIONAL WIZARD
    # Session state keeps track of the current step:
    # 0: Select Subject
    # 1: Select Chapters
    # 2: Select COs
    # 3: Enter Title / Marks / Duration (or use defaults)
    
    step = session_state.get('step', 0)
    
    # Helper to retrieve list of subjects
    subjects = Subject.query.all()
    
    if not subjects:
        return jsonify({
            'message': "There are no subjects in the database yet. Please add a subject first via the Subjects page.",
            'state': session_state
        })

    if step == 0:
        # User is choosing a subject. Check if their message matches any subject code or ID
        matched_subj = None
        for s in subjects:
            if message.lower() in s.code.lower() or message.lower() in s.name.lower() or message == str(s.id):
                matched_subj = s
                break
                
        if matched_subj:
            session_state['subject_id'] = matched_subj.id
            session_state['subject_name'] = matched_subj.name
            session_state['step'] = 1
            
            # Fetch chapters
            chapters = matched_subj.chapters.order_by(Chapter.number).all()
            if not chapters:
                return jsonify({
                    'message': f"Subject '{matched_subj.name}' has no chapters. Please add chapters first.",
                    'state': {'step': 0}
                })
                
            options = [{'id': c.id, 'label': f"Chapter {c.number}: {c.name}"} for c in chapters]
            return jsonify({
                'message': f"Great! You selected <b>{matched_subj.code} - {matched_subj.name}</b>.<br/>"
                           f"Which chapters would you like to include in the paper? You can type 'all' or list them comma-separated (e.g., '1, 2').",
                'options': options,
                'state': session_state
            })
        else:
            options = [{'id': s.id, 'label': f"{s.code} - {s.name}"} for s in subjects]
            return jsonify({
                'message': "Please select a subject first. You can click one of the options below or type the subject code:",
                'options': options,
                'state': session_state
            })
            
    elif step == 1:
        # Selecting chapters
        subj_id = session_state.get('subject_id')
        subject = Subject.query.get(subj_id)
        chapters = subject.chapters.order_by(Chapter.number).all()
        
        selected_ids = []
        if message.lower() == 'all':
            selected_ids = [c.id for c in chapters]
        else:
            # Parse commas or numbers
            parts = [p.strip() for p in message.split(',')]
            for p in parts:
                for c in chapters:
                    if str(c.number) == p or p.lower() in c.name.lower() or str(c.id) == p:
                        selected_ids.append(c.id)
                        
        if not selected_ids:
            # Fallback check if they clicked a button that sent the direct ID
            try:
                ch_id = int(message)
                if ch_id in [c.id for c in chapters]:
                    selected_ids = [ch_id]
            except ValueError:
                pass
                
        if not selected_ids:
            options = [{'id': c.id, 'label': f"Chapter {c.number}: {c.name}"} for c in chapters]
            return jsonify({
                'message': "I couldn't identify the chapters you typed. Please specify chapter numbers (e.g., '1, 2') or click an option below:",
                'options': options,
                'state': session_state
            })
            
        session_state['chapter_ids'] = selected_ids
        session_state['step'] = 2
        
        # Next: fetch COs
        cos = subject.course_outcomes.order_by(CourseOutcome.code).all()
        if not cos:
            # Auto-skip to step 3 if no COs exist
            session_state['co_ids'] = []
            session_state['step'] = 3
            return jsonify({
                'message': "No Course Outcomes (COs) found for this subject, skipping to paper parameters.<br/>"
                           "What is the total marks for the paper? (e.g., '50')",
                'state': session_state
            })
            
        options = [{'id': co.id, 'label': f"{co.code}: {co.description[:40]}..."} for co in cos]
        return jsonify({
            'message': f"Chapters recorded.<br/>Which Course Outcomes (COs) would you like to cover? Type 'all' or select from below (e.g., 'CO1, CO2'):",
            'options': options,
            'state': session_state
        })
        
    elif step == 2:
        # Selecting COs
        subj_id = session_state.get('subject_id')
        subject = Subject.query.get(subj_id)
        cos = subject.course_outcomes.order_by(CourseOutcome.code).all()
        
        selected_ids = []
        if message.lower() == 'all':
            selected_ids = [co.id for co in cos]
        else:
            parts = [p.strip().upper() for p in message.split(',')]
            for p in parts:
                for co in cos:
                    if co.code.upper() == p or str(co.id) == p:
                        selected_ids.append(co.id)
                        
        if not selected_ids:
            # Check button click
            try:
                co_id = int(message)
                if co_id in [co.id for co in cos]:
                    selected_ids = [co_id]
            except ValueError:
                pass
                
        if not selected_ids:
            options = [{'id': co.id, 'label': f"{co.code}: {co.description[:40]}..."} for co in cos]
            return jsonify({
                'message': "I couldn't identify the COs. Please type valid CO codes (e.g., 'CO1, CO2') or click below:",
                'options': options,
                'state': session_state
            })
            
        session_state['co_ids'] = selected_ids
        session_state['step'] = 3
        
        return jsonify({
            'message': "COs recorded.<br/>Please enter the <b>total marks</b> for the question paper (e.g., '50'):",
            'state': session_state
        })
        
    elif step == 3:
        # Enter total marks
        try:
            total_marks = int(message)
            if total_marks <= 0:
                raise ValueError()
        except ValueError:
            return jsonify({
                'message': "Please enter a valid positive integer for total marks (e.g., 20, 50, 100):",
                'state': session_state
            })
            
        session_state['total_marks'] = total_marks
        session_state['step'] = 4
        
        return jsonify({
            'message': f"Marks set to {total_marks}.<br/>Please enter the <b>duration in minutes</b> (e.g., '90' or '120'):",
            'state': session_state
        })
        
    elif step == 4:
        # Enter duration
        try:
            duration = int(message)
            if duration <= 0:
                raise ValueError()
        except ValueError:
            return jsonify({
                'message': "Please enter a valid positive integer for duration in minutes (e.g., 60, 90, 180):",
                'state': session_state
            })
            
        session_state['duration'] = duration
        session_state['step'] = 5
        
        subj_name = session_state.get('subject_name', 'Subject')
        default_title = f"{subj_name} Question Paper"
        
        return jsonify({
            'message': f"Duration set to {duration} mins.<br/>Please enter a <b>Title / Exam Name</b> for the paper, or type 'skip' to use the default \"{default_title}\":",
            'state': session_state
        })
        
    elif step == 5:
        # Enter Title / Term
        title_input = message
        subj_id = session_state.get('subject_id')
        subject = Subject.query.get(subj_id)
        
        if title_input.lower() == 'skip':
            title = f"{subject.name} Examination"
            term = "Session Exam"
        else:
            title = title_input
            term = title_input
            
        # Execute Generation!
        try:
            paper, warnings = generate_paper(
                subject_id=subj_id,
                title=title,
                term=term,
                duration=session_state['duration'],
                total_marks=session_state['total_marks'],
                chapter_ids=session_state['chapter_ids'],
                co_ids=session_state['co_ids'],
                user_id=current_user.id
            )
            
            msg = f"✨ <b>Success!</b> I have generated your question paper <b>\"{paper.title}\"</b>."
            if warnings:
                msg += f"<br/>⚠️ <i>Note: {warnings[0]}</i>"
            
            return jsonify({
                'message': msg,
                'action': 'generated',
                'paper_id': paper.id,
                'state': {} # Reset state
            })
            
        except Exception as e:
            # Let's reset the chatbot state to start over
            return jsonify({
                'message': f"❌ Failed to generate paper: {str(e)}.<br/>Let's start over. Please select a subject:",
                'options': [{'id': s.id, 'label': f"{s.code} - {s.name}"} for s in subjects],
                'state': {'step': 0}
            })
            
    # Default fallback
    return jsonify({
        'message': "Let's generate a question paper! Please select a subject:",
        'options': [{'id': s.id, 'label': f"{s.code} - {s.name}"} for s in subjects],
        'state': {'step': 0}
    })
