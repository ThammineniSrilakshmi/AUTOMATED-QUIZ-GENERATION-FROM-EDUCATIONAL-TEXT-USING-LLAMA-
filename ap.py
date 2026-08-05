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
            quiz_title TEXT,
            source_text TEXT,
            difficulty TEXT,
            questions TEXT NOT NULL,
            num_questions INTEGER NOT NULL,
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

# Function to generate quiz questions from topic/text
def generate_quiz_questions(source_text, num_questions, difficulty):
    """Generate multiple-choice quiz questions from source text using LLaMA 3.2 via Ollama"""
    
    difficulty_instructions = {
        'easy': 'Create easy questions that test basic understanding and recall of key facts.',
        'medium': 'Create medium difficulty questions that require understanding and application of concepts.',
        'hard': 'Create hard questions that require analysis, synthesis, and critical thinking.'
    }
    
    prompt = f"""Based on the following text, generate exactly {num_questions} multiple-choice quiz questions.

{difficulty_instructions.get(difficulty, difficulty_instructions['medium'])}

TEXT:
{source_text}

IMPORTANT INSTRUCTIONS:
1. Generate exactly {num_questions} questions
2. Each question must have exactly 4 options (A, B, C, D)
3. Only ONE option should be correct
4. Provide a brief explanation for the correct answer
5. Questions should be clear, unambiguous, and directly related to the text
6. Make the wrong options plausible but clearly incorrect

OUTPUT FORMAT (STRICT JSON):
{{
  "questions": [
    {{
      "question": "What is...?",
      "options": {{
        "A": "First option",
        "B": "Second option",
        "C": "Third option",
        "D": "Fourth option"
      }},
      "correct_answer": "A",
      "explanation": "Brief explanation why A is correct"
    }}
  ]
}}

Generate the quiz questions now in valid JSON format:"""

    try:
        print(f"[DEBUG] Generating {num_questions} quiz questions...")
        print(f"[DEBUG] Difficulty: {difficulty}")
        print(f"[DEBUG] Source text length: {len(source_text)} characters")
        
        response = requests.post(
            OLLAMA_API_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7,
                "max_tokens": 4000
            },
            timeout=120
        )
        
        print(f"[DEBUG] Ollama API response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            generated_text = result.get('response', '').strip()
            
            print(f"[DEBUG] Generated text length: {len(generated_text)}")
            print(f"[DEBUG] Generated text preview: {generated_text[:200]}...")
            
            # Extract JSON from the response
            json_match = re.search(r'\{[\s\S]*"questions"[\s\S]*\}', generated_text)
            
            if json_match:
                json_str = json_match.group(0)
                quiz_data = json.loads(json_str)
                questions = quiz_data.get('questions', [])
                
                # Validate and clean questions
                validated_questions = []
                for idx, q in enumerate(questions[:num_questions], 1):
                    if all(key in q for key in ['question', 'options', 'correct_answer', 'explanation']):
                        # Ensure all options exist
                        if all(opt in q['options'] for opt in ['A', 'B', 'C', 'D']):
                            q['question_number'] = idx
                            validated_questions.append(q)
                
                print(f"[SUCCESS] Generated {len(validated_questions)} valid questions")
                
                if len(validated_questions) >= num_questions:
                    return validated_questions[:num_questions]
                else:
                    return validated_questions
            else:
                print("[ERROR] Could not find valid JSON in response")
                return None
        else:
            print(f"[ERROR] API returned status {response.status_code}")
            return None
        
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to Ollama. Make sure Ollama is running on localhost:11434")
        return None
    except requests.exceptions.Timeout:
        print("[ERROR] Ollama request timed out")
        return None
    except json.JSONDecodeError as e:
        print(f"[ERROR] JSON parsing failed: {str(e)}")
        print(f"[DEBUG] Response text: {generated_text[:500]}...")
        return None
    except Exception as e:
        print(f"[ERROR] Exception in quiz generation: {str(e)}")
        return None

def generate_pdf(quiz_data, questions, username):
    """Generate PDF from quiz questions and answers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=30,
        alignment=1
    )
    
    question_style = ParagraphStyle(
        'QuestionStyle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#34495E'),
        spaceAfter=10,
        spaceBefore=15
    )
    
    option_style = ParagraphStyle(
        'OptionStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#555555'),
        leftIndent=20,
        spaceAfter=5
    )
    
    answer_style = ParagraphStyle(
        'AnswerStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#16A085'),
        leftIndent=20,
        spaceAfter=15
    )
    
    # Title
    story.append(Paragraph(f"{quiz_data.get('quiz_title', 'Quiz')}", title_style))
    story.append(Paragraph(f"Generated for: {username}", styles['Normal']))
    story.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Paragraph(f"Difficulty: {quiz_data.get('difficulty', 'medium').title()}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Questions and Answers
    for q in questions:
        # Question
        story.append(Paragraph(f"Question {q.get('question_number', '')}: {q['question']}", question_style))
        
        # Options
        for opt_key in ['A', 'B', 'C', 'D']:
            if opt_key in q.get('options', {}):
                is_correct = opt_key == q.get('correct_answer', '')
                prefix = "✓ " if is_correct else "  "
                story.append(Paragraph(f"{prefix}{opt_key}. {q['options'][opt_key]}", option_style))
        
        # Correct Answer and Explanation
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph(f"<b>Correct Answer:</b> {q.get('correct_answer', 'N/A')}", answer_style))
        story.append(Paragraph(f"<b>Explanation:</b> {q.get('explanation', 'N/A')}", answer_style))
        story.append(Spacer(1, 0.2*inch))
    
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
    source_text = data.get('source_text', '').strip()
    num_questions = int(data.get('num_questions', 5))
    difficulty = data.get('difficulty', 'medium')
    quiz_title = data.get('quiz_title', 'Untitled Quiz')
    
    # Validation
    if not source_text or len(source_text) < 50:
        return jsonify({
            'success': False,
            'message': 'Please provide a longer text (at least 50 characters) to generate questions from.'
        })
    
    if num_questions < 1 or num_questions > 20:
        return jsonify({
            'success': False,
            'message': 'Number of questions must be between 1 and 20.'
        })
    
    print(f"\n[INFO] Generating quiz...")
    print(f"[INFO] Title: {quiz_title}")
    print(f"[INFO] Questions: {num_questions}")
    print(f"[INFO] Difficulty: {difficulty}")
    print(f"[INFO] Source text length: {len(source_text)} characters")
    
    # Generate quiz questions using LLM
    questions = generate_quiz_questions(source_text, num_questions, difficulty)
    
    if not questions or len(questions) == 0:
        return jsonify({
            'success': False,
            'message': 'Failed to generate questions. Please ensure Ollama is running and try again with a different text or fewer questions.'
        })
    
    # Save to history
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO quiz_history (user_id, quiz_title, source_text, difficulty, questions, num_questions) VALUES (?, ?, ?, ?, ?, ?)',
            (session['user_id'], quiz_title, source_text, difficulty, json.dumps(questions), len(questions))
        )
        conn.commit()
        quiz_id = cursor.lastrowid
        conn.close()
        
        print(f"[SUCCESS] Generated {len(questions)} questions and saved to database with ID {quiz_id}")
        
        return jsonify({
            'success': True,
            'questions': questions,
            'quiz_id': quiz_id,
            'message': f'Successfully generated {len(questions)} questions!'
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
        'SELECT id, quiz_title, difficulty, num_questions, created_at FROM quiz_history WHERE user_id = ? ORDER BY created_at DESC',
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
    quiz_data = {
        'quiz_title': quiz['quiz_title'],
        'difficulty': quiz['difficulty']
    }
    pdf_buffer = generate_pdf(quiz_data, questions, session.get('username'))
    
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
