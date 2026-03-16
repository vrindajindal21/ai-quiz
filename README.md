# AI-Powered Adaptive Quiz Engine (Peblo AI)

## 🚀 Overview
Peblo is an AI-driven backend system designed to transform static educational content (PDFs) into interactive, traceable, and adaptive learning experiences. This prototype handles the end-to-end pipeline from document ingestion to student performance feedback.

## 📺 Demo Video
Watch the system in action: **[Project Walkthrough (Google Drive)](https://drive.google.com/file/d/1NUzKmrktKFZ10a6xCRaIklcsAnI4dzPo/view?usp=sharing)**

## ✨ Key Features
- **Intelligent Ingestion**: Uses `PyMuPDF` for high-fidelity text extraction.
- **Traceable Chunking**: Content is broken into "Atomic Learning Units," ensuring every question maps directly to a source paragraph.
- **AI Assessment Generation**: Leverages **Google Gemini 1.5/2.0** to create diverse question types (MCQ, True/False, Fill-in-the-blank).
- **Adaptive Difficulty Engine**: A dynamic feedback loop that adjusts level (Easy ↔ Medium ↔ Hard) based on student performance.
- **Modern Backend**: Built with **FastAPI** for high performance and **SQLAlchemy** for reliable data persistence.

## 🛠️ Project Structure
```text
peblo/
├── app/                  # Main Application Logic
│   ├── main.py           # FastAPI Endpoints
│   ├── ingestion.py      # PDF & Text Processing
│   ├── quiz_service.py   # AI Generation & Adaptive Logic
│   ├── models.py         # Database Schema
│   ├── schemas.py        # Pydantic Validation
│   └── database.py       # DB Connection
├── uploads/              # Educational Source Material (PDFs)
├── samples/              # Example JSON Data (for documentation)
├── demo.py               # Automated End-to-End Test Script
├── architecture.md       # Technical Design Document
└── requirements.txt      # Python Dependencies
```

## 🚦 Quick Start

### 1. Setup Environment
```bash
pip install -r requirements.txt
```
Ensure your Gemini API Key is in the `.env` file:
```env
GOOGLE_API_KEY=your_key_here
```

### 2. Launch the Application
```bash
uvicorn app.main:app --reload --port 8080
```

### 3. Run the Automated Demo
In a separate terminal, run:
```bash
python demo.py
```
This script will automatically:
1. Ingest a Science PDF.
2. Trigger the AI Quiz Generation.
3. Fetch the questions.
4. Simulate a student response to verify the Adaptive Logic.

## 📈 API Documentation
Once running, visit `http://127.0.0.1:8080/docs` to interact with the system via Swagger UI.

---
---
### 🔗 GitHub Setup
To push this code to your repository:
1. Run these commands in your terminal:
```bash
git init
git add .
git commit -m "Initial commit: AI-Powered Adaptive Quiz Engine"
git branch -M main
git remote add origin https://github.com/vrindajindal21/ai-quiz.git
git push -u origin main
```

**Submission for Peblo Backend Engineer Internship Challenge**
*Built with focus on Traceability, Scalability, and AI Integration.*
