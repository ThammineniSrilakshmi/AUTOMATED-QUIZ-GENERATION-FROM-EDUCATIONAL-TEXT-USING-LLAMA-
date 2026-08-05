# QuizGen AI - Quick Installation Guide

## 🚀 Quick Start (5 Minutes)

### Prerequisites Checklist

Before starting, make sure you have:

- ✅ Python 3.8 or higher installed
- ✅ pip (Python package installer)
- ✅ Ollama installed and running
- ✅ LLaMA 3.2 model downloaded in Ollama

---

## Step-by-Step Installation

### 1️⃣ Install Ollama

**Windows/Mac/Linux:**
- Visit: https://ollama.ai/download
- Download and install for your operating system
- Follow the installation wizard

**Verify Installation:**
```bash
ollama --version
```

### 2️⃣ Download LLaMA 3.2 Model

```bash
ollama pull llama3.2
```

This will download the AI model (may take a few minutes depending on your internet speed).

### 3️⃣ Start Ollama Server

```bash
ollama serve
```

Keep this terminal window open. Ollama needs to be running for the application to work.

### 4️⃣ Setup QuizGen AI

**Option A: Using the Run Scripts (Easiest)**

**On Windows:**
```bash
# Double-click run.bat
# OR in Command Prompt:
cd quiz_generator
run.bat
```

**On Mac/Linux:**
```bash
cd quiz_generator
chmod +x run.sh
./run.sh
```

**Option B: Manual Setup**

1. **Create Virtual Environment:**
```bash
cd quiz_generator
python -m venv venv
```

2. **Activate Virtual Environment:**

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

3. **Install Dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the Application:**
```bash
python app.py
```

### 5️⃣ Access the Application

Open your web browser and go to:
```
http://localhost:5000
```

---

## 🎯 First Time Usage

1. **Create Account:**
   - Click "Get Started Free" or "Register"
   - Fill in username, email, and password
   - Click "Create Account"

2. **Login:**
   - Enter your credentials
   - Click "Login to Dashboard"

3. **Generate Your First Quiz:**
   - Paste educational text (at least 50 characters)
   - Select number of questions (3-20)
   - Choose difficulty (Easy/Medium/Hard)
   - Click "Generate Questions"
   - Wait 10-30 seconds for generation
   - View results and download PDF

---

## 🔧 Troubleshooting

### Problem: "Connection to Ollama failed"

**Solution:**
1. Check if Ollama is running: Open new terminal and run `ollama serve`
2. Verify model is installed: `ollama list` (should show llama3.2)
3. Test connection: `curl http://localhost:11434/api/generate`

### Problem: "ModuleNotFoundError"

**Solution:**
1. Make sure virtual environment is activated
2. Run: `pip install -r requirements.txt`
3. Restart the application

### Problem: Questions are taking too long

**Solution:**
1. Reduce number of questions
2. Use shorter input text (100-300 words optimal)
3. Check system resources (Ollama needs 8GB+ RAM)
4. Restart Ollama service

### Problem: Database errors

**Solution:**
1. Stop the application
2. Delete `quiz_app.db` file
3. Restart the application (database will be recreated)

---

## 📊 System Requirements

### Minimum Requirements:
- **CPU:** Dual-core processor
- **RAM:** 8GB
- **Storage:** 10GB free space
- **OS:** Windows 10+, macOS 10.15+, or Linux
- **Internet:** For initial setup and model download

### Recommended Requirements:
- **CPU:** Quad-core processor or better
- **RAM:** 16GB or more
- **Storage:** 20GB free space (SSD preferred)
- **OS:** Latest version of Windows/macOS/Linux

---

## 🎨 Features Overview

### ✅ What You Can Do:

1. **Generate Quizzes:**
   - Multiple-choice questions with 4 options
   - Automatic answer key
   - Detailed explanations
   - 3-20 questions per quiz

2. **Customize:**
   - Three difficulty levels
   - Variable question count
   - Any educational subject

3. **Manage:**
   - View quiz history
   - Download as PDF
   - Access anytime
   - User-specific storage

4. **Export:**
   - Professional PDF format
   - Includes all questions and answers
   - Print-ready documents

---

## 📝 Tips for Best Results

### Input Text Guidelines:

✅ **DO:**
- Use clear, well-structured content
- Include key terms and definitions
- Provide at least 100-200 words
- Use factual, educational material
- Include specific details

❌ **DON'T:**
- Use very short texts (< 50 words)
- Include ambiguous language
- Use poorly structured content
- Submit non-educational content

### Example of Good Input:

```
Photosynthesis is the process by which green plants and some other 
organisms use sunlight to synthesize foods from carbon dioxide and 
water. Photosynthesis in plants generally involves the green pigment 
chlorophyll and generates oxygen as a byproduct. The process takes 
place in the chloroplasts, specifically using chlorophyll, the green 
pigment involved in photosynthesis. During photosynthesis, plants 
take in carbon dioxide (CO2) and water (H2O) from the air and soil.
```

---

## 🛡️ Security Notes

- Change the secret key in `app.py` before production use
- Passwords are hashed (not stored in plain text)
- Session-based authentication
- SQL injection protection included
- Always use HTTPS in production

---

## 📞 Getting Help

### Resources:
- **README.md**: Comprehensive documentation
- **SAMPLE_TEXTS.md**: Example texts for testing
- **Contact Page**: Built-in support form

### Common Questions:

**Q: How long does generation take?**
A: Usually 10-30 seconds depending on text length and question count.

**Q: Can I edit generated questions?**
A: Yes, download the PDF and edit as needed.

**Q: Is there a limit on quizzes?**
A: No, you can generate unlimited quizzes.

**Q: What subjects are supported?**
A: Any educational subject with factual content.

---

## 🎓 You're Ready!

Your QuizGen AI is now set up and ready to use. Start by:

1. Opening http://localhost:5000
2. Creating your account
3. Trying the sample text in the dashboard
4. Generating your first quiz!

**Enjoy creating amazing quizzes with AI! 🚀**

---

## 📄 License

This project is provided as-is for educational purposes.

## 🙏 Credits

Built with:
- Flask (Python web framework)
- LLaMA 3.2 (AI model)
- Ollama (Model runner)
- ReportLab (PDF generation)
- Love for education ❤️
