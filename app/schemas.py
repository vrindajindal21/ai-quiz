from pydantic import BaseModel
from typing import List, Optional, Any

class ChunkBase(BaseModel):
    chunk_id: str
    text: str
    grade: int
    subject: str
    topic: str

class QuestionBase(BaseModel):
    question_text: str
    question_type: str
    options: Optional[List[str]] = None
    correct_answer: str
    difficulty: str
    source_chunk_id: int

class QuestionResponse(BaseModel):
    id: int
    question: str
    type: str
    options: Optional[List[str]] = None
    difficulty: str
    source_chunk_id: str

    class Config:
        from_attributes = True

class AnswerSubmission(BaseModel):
    student_id: str
    question_id: int
    selected_answer: str

class SubmissionResult(BaseModel):
    is_correct: bool
    correct_answer: str
    message: str
