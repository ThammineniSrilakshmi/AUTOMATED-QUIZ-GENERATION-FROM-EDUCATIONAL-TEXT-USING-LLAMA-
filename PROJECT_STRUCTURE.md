# QuizGen AI - Project Structure

```
quiz_generator/
│
├── 📄 app.py                          # Main Flask application (Backend)
│   ├── Routes & Controllers
│   ├── Database Operations
│   ├── LLM Integration (Ollama/LLaMA 3.2)
│   ├── PDF Generation
│   └── Authentication System
│
├── 📄 requirements.txt                # Python dependencies
├── 📄 README.md                       # Main documentation
├── 📄 INSTALLATION_GUIDE.md           # Setup instructions
├── 📄 SAMPLE_TEXTS.md                 # Example educational texts
├── 🔧 run.sh                          # Linux/Mac startup script
├── 🔧 run.bat                         # Windows startup script
│
├── 📁 static/                         # Frontend static files
│   │
│   ├── 📁 css/
│   │   └── 📄 style.css              # Main stylesheet
│   │       ├── Vibrant color schemes
│   │       ├── Gradient animations
│   │       ├── Responsive design
│   │       ├── Modern UI components
│   │       └── Dynamic effects
│   │
│   ├── 📁 js/
│   │   └── 📄 main.js                # JavaScript functionality
│   │       ├── Form handling
│   │       ├── AJAX requests
│   │       ├── Dynamic content
│   │       ├── Animations
│   │       └── User interactions
│   │
│   └── 📁 images/                    # Image assets
│       └── (Logo, icons, etc.)
│
├── 📁 templates/                      # HTML Templates
│   │
│   ├── 📄 landing.html               # Home page
│   │   ├── Hero section
│   │   ├── Feature showcase
│   │   ├── How it works
│   │   └── Call-to-action
│   │
│   ├── 📄 register.html              # User registration
│   │   ├── Registration form
│   │   ├── Validation
│   │   └── Visual design
│   │
│   ├── 📄 login.html                 # User login
│   │   ├── Login form
│   │   ├── Remember me
│   │   └── Social login options
│   │
│   ├── 📄 dashboard.html             # Main dashboard
│   │   ├── Input section (text input)
│   │   ├── Configuration (questions, difficulty)
│   │   ├── Results display
│   │   ├── Quick actions
│   │   └── Statistics
│   │
│   ├── 📄 history.html               # Quiz history
│   │   ├── Table of past quizzes
│   │   ├── Filter/search
│   │   ├── View/download actions
│   │   └── Statistics cards
│   │
│   ├── 📄 view_quiz.html             # Individual quiz view
│   │   ├── Quiz metadata
│   │   ├── Question display
│   │   ├── Answers & explanations
│   │   └── Download option
│   │
│   ├── 📄 about.html                 # About page
│   │   ├── Mission statement
│   │   ├── Feature details
│   │   ├── How it works
│   │   └── Technology stack
│   │
│   └── 📄 contact.html               # Contact page
│       ├── Contact form
│       ├── Contact information
│       ├── FAQ section
│       └── Support options
│
└── 💾 quiz_app.db                    # SQLite Database (auto-generated)
    ├── users table
    │   ├── id
    │   ├── username
    │   ├── email
    │   ├── password (hashed)
    │   └── created_at
    │
    └── quiz_history table
        ├── id
        ├── user_id
        ├── source_text
        ├── questions (JSON)
        ├── num_questions
        ├── difficulty
        └── created_at
```

## 🎨 Design System

### Color Palette:
- **Primary:** `#6366f1` (Indigo)
- **Secondary:** `#ec4899` (Pink)
- **Accent:** `#f59e0b` (Amber)
- **Success:** `#10b981` (Green)
- **Danger:** `#ef4444` (Red)
- **Info:** `#3b82f6` (Blue)

### Gradients:
1. Purple-Pink: `#667eea → #764ba2`
2. Pink-Red: `#f093fb → #f5576c`
3. Blue-Cyan: `#4facfe → #00f2fe`
4. Green-Teal: `#43e97b → #38f9d7`
5. Pink-Yellow: `#fa709a → #fee140`
6. Cyan-Purple: `#30cfd0 → #330867`

## 🔄 Application Flow

```
User Journey:
│
├── 1. Landing Page
│   └── View features → Register/Login
│
├── 2. Registration
│   └── Create account → Login
│
├── 3. Login
│   └── Authenticate → Dashboard
│
├── 4. Dashboard
│   ├── Input text
│   ├── Configure settings
│   ├── Generate questions (AI processing)
│   └── View results
│
├── 5. View Results
│   ├── Review questions
│   ├── Download PDF
│   └── Save to history
│
├── 6. History
│   ├── Browse past quizzes
│   ├── View details
│   └── Download PDFs
│
└── 7. Additional Pages
    ├── About (information)
    └── Contact (support)
```

## 🔌 API Integration

```
Frontend ←→ Flask Backend ←→ Ollama ←→ LLaMA 3.2
   │              │              │
   │              │              └── AI Model
   │              │
   │              └── SQLite Database
   │
   └── User Interface
```

## 🛠️ Technology Stack

### Backend:
- **Framework:** Flask 3.0.0
- **Database:** SQLite
- **ORM:** Native SQL with sqlite3
- **Authentication:** Werkzeug (password hashing)
- **PDF:** ReportLab 4.0.7
- **HTTP Client:** Requests 2.31.0

### Frontend:
- **HTML5** - Structure
- **CSS3** - Styling (Custom, no frameworks)
- **JavaScript** - Interactivity (Vanilla JS)
- **Fonts:** Google Fonts (Poppins)

### AI/ML:
- **Model:** LLaMA 3.2
- **Runner:** Ollama
- **API:** REST (JSON)

## 📊 Features Matrix

| Feature | Status | Description |
|---------|--------|-------------|
| User Registration | ✅ | Create accounts with secure password hashing |
| User Login | ✅ | Session-based authentication |
| Quiz Generation | ✅ | AI-powered MCQ creation |
| Difficulty Levels | ✅ | Easy, Medium, Hard |
| PDF Export | ✅ | Professional formatted PDFs |
| Quiz History | ✅ | View all past quizzes |
| Responsive Design | ✅ | Works on all devices |
| Dynamic UI | ✅ | Animations and transitions |
| Contact Form | ✅ | User support |

## 🎯 Key Components

### 1. Authentication System
- Secure password hashing
- Session management
- Login required decorators
- User-specific data access

### 2. AI Integration
- Ollama API connection
- LLaMA 3.2 prompt engineering
- JSON response parsing
- Fallback mechanism

### 3. Database Management
- User table (credentials)
- Quiz history table
- Automatic initialization
- Query optimization

### 4. PDF Generation
- ReportLab integration
- Custom styling
- Professional formatting
- Download functionality

### 5. Frontend Design
- Vibrant color schemes
- Smooth animations
- Responsive layout
- Modern UI components

## 📈 Scalability Considerations

### Current Architecture:
- Single server deployment
- SQLite database
- Session-based auth
- Local file storage

### Future Enhancements:
- PostgreSQL/MySQL migration
- Redis session storage
- Cloud file storage (S3)
- Load balancing
- Caching layer
- API rate limiting
- Multi-language support

## 🔒 Security Features

1. **Password Security:**
   - Werkzeug password hashing
   - No plain text storage

2. **Session Security:**
   - Secure session cookies
   - Session timeout

3. **SQL Injection Protection:**
   - Parameterized queries
   - No raw SQL execution

4. **CSRF Protection:**
   - Flask built-in protection
   - Form tokens

5. **XSS Prevention:**
   - Template auto-escaping
   - Input sanitization

## 📱 Responsive Breakpoints

- **Desktop:** > 968px
- **Tablet:** 640px - 968px
- **Mobile:** < 640px

All pages are fully responsive with mobile-first design principles.
