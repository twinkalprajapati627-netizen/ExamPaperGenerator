# AI Question Paper Generator with Chatbot Interface

A premium, interactive web application built with Python Flask, SQLite, and glassmorphic vanilla CSS. It allows academic instructors to manage subjects, chapters, Course Outcomes (COs), and a question bank, and automatically generate question papers using a conversational chatbot assistant.

## Features

- **Conversational AI Chatbot**: Seamless interactive chat interface to generate papers. Integrates with the Gemini API to parse natural language, and falls back to an interactive guided chat wizard if no API key is present.
- **Syllabus & Course Outcomes**: Organize question banks by Subject, Chapters, and Course Outcomes (COs).
- **Academic Question Bank**: Manage questions with marks, difficulties (Easy, Medium, Hard), and Bloom's Taxonomy levels (Remember, Understand, Apply, Analyze, Evaluate, Create).
- **Bulk Import/Export**: Import multiple questions instantly using Microsoft Excel sheets (`.xlsx`). Export generated papers or full question banks.
- **Academic PDF compilation**: Generates print-ready PDFs using ReportLab with standard university header, canditate instructions, and marks summaries.
- **Analytics Dashboard**: Dynamic charts using Chart.js showing questions coverage across chapters, COs, difficulty, and Bloom levels.

---

## Installation & Setup

### 1. Clone/Locate Directory
Navigate to the project root directory:
```bash
cd C:\Users\ujm24\.gemini\antigravity\scratch\QuestionPaperGenerator
```

### 2. Install Dependencies
Make sure Python is installed, then run:
```bash
python -m pip install -r requirements.txt
```

### 3. Setup Environment Variables
Open the `.env` file and configure your settings:
```ini
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your_secret_session_key
DATABASE_URL=sqlite:///database/question_paper.db

# Optional: Add your Google Gemini API Key for natural language chatbot interactions
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run the Application
Start the Flask local development server:
```bash
python -m flask run
```
The application will be accessible at: [http://127.0.0.1:5000](http://127.0.0.1:5000)

### 5. Running Automated Tests
To run the verification test suite, run:
```bash
python -m unittest tests/test_generation.py
```

---

## Sample Data (Auto-Seeded)
On first launch, the database will automatically create all tables and seed a sample subject:
- **Subject**: *CS101 - Introduction to Computer Science*
- **Syllabus**: 3 Chapters & 3 Course Outcomes (COs)
- **Question Bank**: 18 sample questions of varying marks (2M, 5M, 10M), difficulties, and Bloom levels.

You can instantly register a new account, log in, open the **AI Chatbot**, and click on the options to generate a question paper for CS101.
