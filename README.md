# QuizGen AI - Automated Quiz Question Generator

An advanced AI-powered web application that automatically generates personalized multiple-choice quiz questions from educational text using LLaMA 3.2 via Ollama.

## Features

- 🤖 **AI-Powered Generation**: Leverages LLaMA 3.2 through Ollama for intelligent question generation
- ⚡ **Lightning Fast**: Generate quiz questions in seconds
- 🎯 **Customizable Difficulty**: Choose from Easy, Medium, or Hard difficulty levels
- 📊 **History Tracking**: Access all your previously generated quizzes
- 📥 **PDF Export**: Download beautifully formatted PDFs of your quizzes
- 🎨 **Modern UI**: Dynamic, vibrant design with smooth animations
- 👥 **User Management**: Secure registration and login system
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **AI Model**: LLaMA 3.2 via Ollama
- **Frontend**: HTML5, CSS3, JavaScript
- **PDF Generation**: ReportLab
- **Styling**: Custom CSS with vibrant gradients and animations

## Prerequisites

Before you begin, ensure you have the following installed:

1. **Python 3.8+**
   ```bash
   python --version
   ```

2. **Ollama** (for running LLaMA 3.2)
   - Download from: https://ollama.ai
   - Install Ollama following the instructions for your OS

3. **LLaMA 3.2 Model**
   ```bash
   ollama pull llama3.2
   ```

## Installation

### Step 1: Clone or Download the Project

Place all the project files in a directory called `quiz_generator`.

### Step 2: Create a Virtual Environment (Recommended)

```bash
cd quiz_generator
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Ollama is Running

Make sure Ollama is running on your system:

```bash
# Check if Ollama is running
curl http://localhost:11434/api/generate

# If not running, start Ollama
ollama serve
```

### Step 5: Start the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage Guide

### 1. Register an Account

- Navigate to `http://localhost:5000`
- Click on "Get Started Free" or "Register"
- Fill in your username, email, and password
- Click "Create Account"

### 2. Login

- Go to the login page
- Enter your credentials
- Click "Login to Dashboard"

### 3. Generate Quiz Questions

1. From the dashboard, paste your educational text in the input area
2. Select the number of questions (3-20)
3. Choose difficulty level (Easy, Medium, Hard)
4. Click "Generate Questions"
5. Wait a few moments while the AI processes your text
6. View the generated questions in the "Generated Quiz" tab

### 4. Download PDF

- Click the "Download PDF" button on any quiz
- The PDF will be saved with all questions, options, answers, and explanations

### 5. View History

- Navigate to the "History" page from the navigation menu
- See all your previously generated quizzes
- View or download any past quiz

## Project Structure

```
quiz_generator/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── quiz_app.db                # SQLite database (created automatically)
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet with vibrant design
│   └── js/
│       └── main.js            # JavaScript for interactivity
└── templates/
    ├── landing.html           # Landing page
    ├── register.html          # Registration page
    ├── login.html             # Login page
    ├── dashboard.html         # Main dashboard
    ├── history.html           # Quiz history
    ├── view_quiz.html         # Individual quiz view
    ├── about.html             # About page
    └── contact.html           # Contact page
```

## Configuration

### Database

The application uses SQLite by default. The database file (`quiz_app.db`) is created automatically on first run.

### Ollama Configuration

If Ollama is running on a different port or host, update the configuration in `app.py`:

```python
OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"
```

### Secret Key

For production, change the secret key in `app.py`:

```python
app.secret_key = 'your-secure-secret-key-here'
```

## Tips for Best Results

1. **Text Length**: Use at least 100-200 words for better quality questions
2. **Content Quality**: Well-structured, clear educational content works best
3. **Difficulty Levels**:
   - Easy: Basic recall and understanding
   - Medium: Application and analysis
   - Hard: Complex reasoning and synthesis
4. **Number of Questions**: Start with 5 questions to test the quality

## Troubleshooting

### Ollama Connection Issues

If you get connection errors:

1. Ensure Ollama is running: `ollama serve`
2. Verify the model is installed: `ollama list`
3. Test the connection: `curl http://localhost:11434/api/generate`

### Database Issues

If you encounter database errors:

1. Delete `quiz_app.db`
2. Restart the application to recreate the database

### Slow Generation

If question generation is slow:

1. Check your system resources
2. Reduce the number of questions
3. Use shorter input text
4. Ensure Ollama has sufficient RAM (8GB+ recommended)

## API Endpoints

- `GET /` - Landing page
- `GET /register` - Registration page
- `POST /register` - Create new user account
- `GET /login` - Login page
- `POST /login` - Authenticate user
- `GET /logout` - Logout user
- `GET /dashboard` - Main dashboard (requires login)
- `POST /generate` - Generate quiz questions (requires login)
- `GET /history` - View quiz history (requires login)
- `GET /quiz/<id>` - View specific quiz (requires login)
- `GET /download/<id>` - Download quiz as PDF (requires login)
- `GET /about` - About page
- `GET /contact` - Contact page
- `POST /contact` - Submit contact form

## Security Features

- Password hashing using Werkzeug
- Session-based authentication
- CSRF protection (built into Flask)
- SQL injection prevention (parameterized queries)
- Login required decorators for protected routes

## Future Enhancements

- [ ] Multiple question types (True/False, Fill-in-the-blank)
- [ ] Question editing interface
- [ ] Bulk quiz generation
- [ ] Quiz sharing functionality
- [ ] Analytics and insights
- [ ] Integration with LMS platforms
- [ ] Mobile app

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## License

This project is licensed under the MIT License.

## Support

For support, please:
- Check the FAQ in the About page
- Email: support@quizgen.ai
- Open an issue on the project repository

## Acknowledgments

- Built with Flask framework
- Powered by LLaMA 3.2 via Ollama
- PDF generation using ReportLab
- Inspired by modern educational technology needs

## Version History

- **v1.0.0** (Current)
  - Initial release
  - Basic quiz generation
  - User authentication
  - PDF export
  - History tracking
  - Dynamic UI design

---

Made with ❤️ for educators and learners worldwide
