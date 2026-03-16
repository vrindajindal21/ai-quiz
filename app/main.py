from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil

from . import models, schemas, database, ingestion, quiz_service
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Peblo Quiz Engine")

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.get("/")
def read_root():
    return {"message": "Welcome to Peblo Content Ingestion & Quiz Engine API"}

@app.post("/ingest")
async def ingest_content(
    file: UploadFile = File(...), 
    grade: int = 1, 
    subject: str = "Math", 
    topic: str = "General", 
    db: Session = Depends(get_db)
):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Extract and clean text
    raw_text = ingestion.extract_text_from_pdf(file_path)
    cleaned_text = ingestion.clean_text(raw_text)
    
    # Store source doc
    source_doc = models.SourceDocument(
        filename=file.filename,
        grade=grade,
        subject=subject,
        topic=topic
    )
    db.add(source_doc)
    db.commit()
    db.refresh(source_doc)
    
    # Chunk and store chunks
    chunks = ingestion.chunk_content(cleaned_text, f"SRC_{source_doc.id:03d}", {
        "grade": grade,
        "subject": subject,
        "topic": topic
    })
    
    db_chunks = []
    for chunk_data in chunks:
        db_chunk = models.ContentChunk(
            chunk_id=chunk_data["chunk_id"],
            source_id=source_doc.id,
            text=chunk_data["text"],
            grade=chunk_data["grade"],
            subject=chunk_data["subject"],
            topic=chunk_data["topic"]
        )
        db.add(db_chunk)
        db_chunks.append(db_chunk)
    
    db.commit()
    
    return {
        "source_id": f"SRC_{source_doc.id:03d}",
        "filename": file.filename,
        "chunks_extracted": len(db_chunks)
    }

@app.post("/generate-quiz")
async def generate_quiz(source_id: str, db: Session = Depends(get_db)):
    # source_id is like SRC_001
    sid = int(source_id.split("_")[1])
    chunks = db.query(models.ContentChunk).filter(models.ContentChunk.source_id == sid).all()
    
    if not chunks:
        raise HTTPException(status_code=404, detail="Source not found or no chunks")
        
    total_questions = 0
    for chunk in chunks:
        questions = quiz_service.generate_questions_for_chunk(chunk.text, chunk.id, db)
        total_questions += len(questions)
        
    return {"message": f"Generated {total_questions} questions for source {source_id}"}

@app.get("/quiz")
async def get_quiz(
    topic: Optional[str] = None, 
    difficulty: str = "easy", 
    limit: int = 5,
    db: Session = Depends(get_db)
):
    query = db.query(models.QuizQuestion)
    
    if topic:
        query = query.join(models.ContentChunk).filter(models.ContentChunk.topic.ilike(f"%{topic}%"))
    
    query = query.filter(models.QuizQuestion.difficulty == difficulty.lower())
    
    questions = query.limit(limit).all()
    
    result = []
    for q in questions:
        result.append({
            "id": q.id,
            "question": q.question_text,
            "type": q.question_type,
            "options": q.options,
            "difficulty": q.difficulty,
            "source_chunk_id": q.chunk.chunk_id
        })
        
    return result

@app.post("/submit-answer")
async def submit_answer(submission: schemas.AnswerSubmission, db: Session = Depends(get_db)):
    question = db.query(models.QuizQuestion).filter(models.QuizQuestion.id == submission.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
        
    is_correct = submission.selected_answer.strip().lower() == question.correct_answer.strip().lower()
    
    # Adaptive logic: update student's "level" or just return next suggested difficulty
    next_diff = quiz_service.get_next_difficulty(question.difficulty, is_correct)
    
    # Store entry
    db_submission = models.StudentSubmission(
        student_id=submission.student_id,
        question_id=submission.question_id,
        selected_answer=submission.selected_answer,
        is_correct=1 if is_correct else 0,
        difficulty_at_time=question.difficulty
    )
    db.add(db_submission)
    db.commit()
    
    return {
        "is_correct": is_correct,
        "correct_answer": question.correct_answer,
        "next_suggested_difficulty": next_diff,
        "message": "Correct! Moving up." if is_correct else "Incorrect. Let's try an easier one."
    }
