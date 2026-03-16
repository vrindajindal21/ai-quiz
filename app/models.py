from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from .database import Base

class SourceDocument(Base):
    __tablename__ = "source_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, index=True)
    grade = Column(Integer, nullable=True)
    subject = Column(String, nullable=True)
    topic = Column(String, nullable=True)
    chunks = relationship("ContentChunk", back_populates="source")

class ContentChunk(Base):
    __tablename__ = "content_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    chunk_id = Column(String, unique=True, index=True)
    source_id = Column(Integer, ForeignKey("source_documents.id"))
    text = Column(Text)
    grade = Column(Integer)
    subject = Column(String)
    topic = Column(String)
    
    source = relationship("SourceDocument", back_populates="chunks")
    questions = relationship("QuizQuestion", back_populates="chunk")

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text)
    question_type = Column(String) # MCQ, T/F, FillInTheBlank
    options = Column(JSON, nullable=True)
    correct_answer = Column(String)
    difficulty = Column(String) # easy, medium, hard
    source_chunk_id = Column(Integer, ForeignKey("content_chunks.id"))
    
    chunk = relationship("ContentChunk", back_populates="questions")

class StudentSubmission(Base):
    __tablename__ = "student_submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, index=True)
    question_id = Column(Integer, ForeignKey("quiz_questions.id"))
    selected_answer = Column(String)
    is_correct = Column(Integer) # 1 for True, 0 for False
    difficulty_at_time = Column(String)
