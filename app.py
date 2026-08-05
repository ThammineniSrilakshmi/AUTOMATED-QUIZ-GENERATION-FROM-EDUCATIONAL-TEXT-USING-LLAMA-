import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import requests
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
import re

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['DATABASE'] = 'quiz_app.db'

# Ollama API configuration
OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"

# Database initialization
def init_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Quiz history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            source_text TEXT NOT NULL,
            questions TEXT NOT NULL,
            num_questions INTEGER NOT NULL,
            difficulty TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Database helper functions
def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

# Enhanced question generation function
def generate_questions_with_llm(text, num_questions=5, difficulty="medium"):
    """Generate MCQ questions using LLaMA 3.2 via Ollama with improved parsing"""
    
    # Create a more structured prompt
    prompt = f"""You are an expert educator creating multiple-choice quiz questions. 

Based on the following text, create {num_questions} multiple-choice questions at {difficulty} difficulty level.

TEXT TO ANALYZE:
{text}

INSTRUCTIONS:
- Create exactly {num_questions} questions
- Each question must have 4 options (A, B, C, D)
- One option must be clearly correct
- Provide a brief explanation for each correct answer
- Questions should test understanding of key concepts from the text
- Difficulty level: {difficulty}

REQUIRED FORMAT - Respond ONLY with valid JSON in this exact structure:
[
  {{
    "question": "Your question text here?",
    "options": {{
      "A": "First option text",
      "B": "Second option text",
      "C": "Third option text",
      "D": "Fourth option text"
    }},
    "correct_answer": "A",
    "explanation": "Brief explanation of why this answer is correct"
  }}
]

Important: Return ONLY the JSON array. No additional text before or after. No markdown formatting."""

    try:
        print(f"[DEBUG] Attempting to generate {num_questions} questions at {difficulty} difficulty")
        print(f"[DEBUG] Text length: {len(text)} characters")
        
        # Try Ollama API
        response = requests.post(
            OLLAMA_API_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7,
                "max_tokens": 2000
            },
            timeout=180  # Increased timeout
        )
        
        print(f"[DEBUG] Ollama API response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            generated_text = result.get('response', '')
            
            print(f"[DEBUG] Generated text length: {len(generated_text)}")
            print(f"[DEBUG] First 500 chars: {generated_text[:500]}")
            
            # Try to extract and parse JSON
            questions = extract_and_parse_json(generated_text, num_questions)
            
            if questions and len(questions) > 0:
                print(f"[DEBUG] Successfully generated {len(questions)} questions")
                return questions
            else:
                print("[DEBUG] JSON parsing failed, trying alternative extraction")
                questions = extract_questions_alternative(generated_text, num_questions)
                if questions and len(questions) > 0:
                    return questions
        
        print("[DEBUG] Ollama API failed or returned no questions, using intelligent fallback")
        
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to Ollama. Make sure Ollama is running on localhost:11434")
    except requests.exceptions.Timeout:
        print("[ERROR] Ollama request timed out")
    except Exception as e:
        print(f"[ERROR] Exception in question generation: {str(e)}")
    
    # Intelligent fallback that analyzes the text
    return generate_intelligent_fallback(text, num_questions, difficulty)

def extract_and_parse_json(text, expected_count):
    """Extract and parse JSON from LLM response with multiple strategies"""
    
    # Strategy 1: Find JSON array directly
    try:
        # Remove markdown code blocks if present
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        # Find the JSON array
        start_idx = text.find('[')
        end_idx = text.rfind(']') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = text[start_idx:end_idx]
            questions = json.loads(json_str)
            
            # Validate the structure
            if isinstance(questions, list) and len(questions) > 0:
                valid_questions = []
                for q in questions:
                    if validate_question_structure(q):
                        valid_questions.append(q)
                
                if len(valid_questions) > 0:
                    return valid_questions[:expected_count]
    except json.JSONDecodeError as e:
        print(f"[DEBUG] JSON decode error: {e}")
    except Exception as e:
        print(f"[DEBUG] Error in extract_and_parse_json: {e}")
    
    return None

def extract_questions_alternative(text, num_questions):
    """Alternative method to extract questions from less structured text"""
    questions = []
    
    # Try to find question patterns
    question_pattern = r'(?:Question\s+\d+:|^\d+\.|\*\*Question\s+\d+:?\*\*)\s*(.+?)(?=Question\s+\d+:|^\d+\.|\*\*Question\s+\d+:?|$)'
    
    matches = re.finditer(question_pattern, text, re.MULTILINE | re.DOTALL)
    
    for match in matches:
        question_block = match.group(0)
        
        # Try to extract question components
        q_text = re.search(r'(?:Question\s+\d+:|^\d+\.|\*\*Question.*?\*\*)\s*(.+?)(?=A\.|Options:|\n\n)', question_block, re.DOTALL)
        
        if q_text:
            question_obj = {
                "question": q_text.group(1).strip(),
                "options": {},
                "correct_answer": "A",
                "explanation": "Based on the provided text."
            }
            
            # Extract options
            for option in ['A', 'B', 'C', 'D']:
                option_pattern = rf'{option}[.:\)]\s*(.+?)(?=[A-D][.:\)]|\n\n|Correct|Answer|Explanation|$)'
                option_match = re.search(option_pattern, question_block, re.DOTALL)
                if option_match:
                    question_obj["options"][option] = option_match.group(1).strip()
            
            # Extract correct answer
            answer_pattern = r'(?:Correct\s+Answer|Answer):\s*([A-D])'
            answer_match = re.search(answer_pattern, question_block)
            if answer_match:
                question_obj["correct_answer"] = answer_match.group(1)
            
            # Extract explanation
            expl_pattern = r'(?:Explanation|Reasoning):\s*(.+?)(?=Question|\n\n|$)'
            expl_match = re.search(expl_pattern, question_block, re.DOTALL)
            if expl_match:
                question_obj["explanation"] = expl_match.group(1).strip()
            
            if len(question_obj["options"]) >= 4:
                questions.append(question_obj)
    
    return questions[:num_questions] if questions else None

def validate_question_structure(question):
    """Validate that a question has the required structure"""
    required_keys = ['question', 'options', 'correct_answer', 'explanation']
    
    if not all(key in question for key in required_keys):
        return False
    
    if not isinstance(question['options'], dict):
        return False
    
    if len(question['options']) < 4:
        return False
    
    if question['correct_answer'] not in question['options']:
        return False
    
    return True

def generate_intelligent_fallback(text, num_questions, difficulty):
    """Generate questions by analyzing the text structure"""
    questions = []
    
    # Split text into sentences
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if len(s.strip()) > 20]
    
    if len(sentences) < 3:
        return generate_simple_fallback(text, num_questions, difficulty)
    
    # Extract key concepts (simple approach)
    words = text.lower().split()
    word_freq = {}
    stop_words = {'the', 'is', 'are', 'was', 'were', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
    
    for word in words:
        word = re.sub(r'[^\w\s]', '', word)
        if len(word) > 4 and word not in stop_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    key_concepts = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:num_questions * 2]
    
    # Generate questions based on sentences and key concepts
    for i in range(min(num_questions, len(sentences))):
        sentence = sentences[i]
        concept = key_concepts[i][0] if i < len(key_concepts) else "concept"
        
        # Create a question from the sentence
        question_text = create_question_from_sentence(sentence, concept, difficulty)
        
        # Generate plausible options
        correct_answer = extract_answer_from_sentence(sentence, concept)
        options = generate_options(correct_answer, concept, difficulty)
        
        questions.append({
            "question": question_text,
            "options": options,
            "correct_answer": "A",
            "explanation": f"This information is directly stated in the text: '{sentence[:100]}...'"
        })
    
    return questions

def create_question_from_sentence(sentence, concept, difficulty):
    """Create a question from a sentence"""
    # Simple question templates
    templates = [
        f"According to the text, what is mentioned about {concept}?",
        f"What does the text state regarding {concept}?",
        f"Which of the following is true about {concept} based on the text?",
        f"The text indicates that {concept} is:",
        f"What key information does the text provide about {concept}?"
    ]
    
    import random
    return random.choice(templates)

def extract_answer_from_sentence(sentence, concept):
    """Extract a key phrase from sentence as answer"""
    # Simple extraction - take a meaningful part of the sentence
    words = sentence.split()
    if len(words) > 10:
        return ' '.join(words[:10]) + "..."
    return sentence

def generate_options(correct_answer, concept, difficulty):
    """Generate plausible wrong answers"""
    options = {"A": correct_answer}
    
    # Generate distractors
    distractors = [
        f"Information not mentioned in the text about {concept}",
        f"An alternative interpretation regarding {concept}",
        f"A different aspect not covered in the passage"
    ]
    
    options["B"] = distractors[0]
    options["C"] = distractors[1]
    options["D"] = distractors[2]
    
    return options

def generate_simple_fallback(text, num_questions, difficulty):
    """Simple fallback when text analysis fails"""
    questions = []
    for i in range(min(num_questions, 5)):
        questions.append({
            "question": f"Based on the provided text, what is a key concept discussed? (Question {i+1})",
            "options": {
                "A": "The main topic presented in the text",
                "B": "An unrelated concept not in the text",
                "C": "Information contradicting the text",
                "D": "Details not mentioned in the passage"
            },
            "correct_answer": "A",
            "explanation": "This answer reflects the main concepts discussed in the provided text. Please review the generated questions and refer to the original text for specific details."
        })
    return questions

# Generate PDF with questions
def generate_pdf(questions, username):
    """Generate PDF document with quiz questions"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    question_style = ParagraphStyle(
        'QuestionStyle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    
    option_style = ParagraphStyle(
        'OptionStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#555555'),
        leftIndent=20,
        spaceAfter=5
    )
    
    # Title
    story.append(Paragraph("Quiz Questions", title_style))
    story.append(Paragraph(f"Generated for: {username}", styles['Normal']))
    story.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Questions
    for idx, q in enumerate(questions, 1):
        # Question
        story.append(Paragraph(f"Question {idx}: {q['question']}", question_style))
        
        # Options
        for option_key in ['A', 'B', 'C', 'D']:
            if option_key in q['options']:
                story.append(Paragraph(f"{option_key}. {q['options'][option_key]}", option_style))
        
        story.append(Spacer(1, 0.1*inch))
        
        # Correct answer
        story.append(Paragraph(f"<b>Correct Answer:</b> {q['correct_answer']}", styles['Normal']))
        story.append(Paragraph(f"<b>Explanation:</b> {q['explanation']}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('landing'))

@app.route('/landing')
def landing():
    return render_template('landing.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if not all([username, email, password]):
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        hashed_password = generate_password_hash(password)
        
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                (username, email, hashed_password)
            )
            conn.commit()
            conn.close()
            return jsonify({'success': True, 'message': 'Registration successful'})
        except sqlite3.IntegrityError:
            return jsonify({'success': False, 'message': 'Username or email already exists'})
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        conn = get_db()
        cursor = conn.cursor()
        user = cursor.execute(
            'SELECT * FROM users WHERE username = ?',
            (username,)
        ).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Invalid username or password'})
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('landing'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=session.get('username'))

@app.route('/generate', methods=['POST'])
@login_required
def generate():
    data = request.get_json()
    text = data.get('text', '')
    num_questions = int(data.get('num_questions', 5))
    difficulty = data.get('difficulty', 'medium')
    
    if not text or len(text.strip()) < 50:
        return jsonify({
            'success': False,
            'message': 'Please provide at least 50 characters of text'
        })
    
    print(f"\n[INFO] Generating {num_questions} questions at {difficulty} difficulty")
    print(f"[INFO] Text preview: {text[:200]}...")
    
    # Generate questions
    questions = generate_questions_with_llm(text, num_questions, difficulty)
    
    if not questions or len(questions) == 0:
        return jsonify({
            'success': False,
            'message': 'Failed to generate questions. Please try again or check if Ollama is running.'
        })
    
    # Save to history
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO quiz_history (user_id, source_text, questions, num_questions, difficulty) VALUES (?, ?, ?, ?, ?)',
            (session['user_id'], text[:500], json.dumps(questions), num_questions, difficulty)
        )
        conn.commit()
        quiz_id = cursor.lastrowid
        conn.close()
        
        print(f"[SUCCESS] Generated {len(questions)} questions and saved to database")
        
        return jsonify({
            'success': True,
            'questions': questions,
            'quiz_id': quiz_id
        })
    except Exception as e:
        print(f"[ERROR] Failed to save quiz: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error saving quiz: {str(e)}'
        })

@app.route('/history')
@login_required
def history():
    conn = get_db()
    cursor = conn.cursor()
    quizzes = cursor.execute(
        'SELECT id, source_text, num_questions, difficulty, created_at FROM quiz_history WHERE user_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    
    return render_template('history.html', quizzes=quizzes, username=session.get('username'))

@app.route('/quiz/<int:quiz_id>')
@login_required
def view_quiz(quiz_id):
    conn = get_db()
    cursor = conn.cursor()
    quiz = cursor.execute(
        'SELECT * FROM quiz_history WHERE id = ? AND user_id = ?',
        (quiz_id, session['user_id'])
    ).fetchone()
    conn.close()
    
    if not quiz:
        return redirect(url_for('history'))
    
    questions = json.loads(quiz['questions'])
    return render_template('view_quiz.html', quiz=quiz, questions=questions, username=session.get('username'))

@app.route('/download/<int:quiz_id>')
@login_required
def download_quiz(quiz_id):
    conn = get_db()
    cursor = conn.cursor()
    quiz = cursor.execute(
        'SELECT * FROM quiz_history WHERE id = ? AND user_id = ?',
        (quiz_id, session['user_id'])
    ).fetchone()
    conn.close()
    
    if not quiz:
        return "Quiz not found", 404
    
    questions = json.loads(quiz['questions'])
    pdf_buffer = generate_pdf(questions, session.get('username'))
    
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'quiz_{quiz_id}_{datetime.now().strftime("%Y%m%d")}.pdf'
    )

@app.route('/about')
def about():
    return render_template('about.html', username=session.get('username'))

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        data = request.get_json()
        # Here you would typically send an email or save to database
        return jsonify({'success': True, 'message': 'Thank you for your message! We will get back to you soon.'})
    
    return render_template('contact.html', username=session.get('username'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
