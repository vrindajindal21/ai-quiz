import os
import json
from google import genai
from typing import List, Dict, Optional
from .models import QuizQuestion, ContentChunk, StudentSubmission
from sqlalchemy.orm import Session
from dotenv import load_dotenv

load_dotenv()

# Prioritize GEMINI_API_KEY if provided, fallback to GOOGLE_API_KEY
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

def generate_questions_for_chunk(chunk_text: str, chunk_id: int, db: Session):
    prompt = f"""
    Generate 3 quiz questions based on the following educational content:
    "{chunk_text}"
    
    The questions should be of various types: MCQ, True/False, and Fill in the blank.
    Provide the output in a JSON list format like this:
    [
      {{
        "question": "The question text",
        "type": "MCQ",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "answer": "Option B",
        "difficulty": "easy"
      }},
      ...
    ]
    Valid types: MCQ, True/False, Fill in the blank.
    Difficulties: easy, medium, hard.
    For True/False, options should be ["True", "False"].
    For Fill in the blank, options should be null or empty.
    """
    
    # Try multiple models in case of quota issues
    models_to_try = ['gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-3-flash-preview']
    
    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:-3].strip()
            elif text.startswith("```"):
                text = text[3:-3].strip()
                
            questions_data = json.loads(text)
            
            questions = []
            for q_data in questions_data:
                q = QuizQuestion(
                    question_text=q_data["question"],
                    question_type=q_data["type"],
                    options=q_data.get("options"),
                    correct_answer=q_data["answer"],
                    difficulty=q_data.get("difficulty", "medium"),
                    source_chunk_id=chunk_id
                )
                db.add(q)
                questions.append(q)
            db.commit()
            print(f"Successfully generated questions using {model_name}")
            return questions
        except Exception as e:
            print(f"Model {model_name} failed: {e}")
            continue # Try next model
            
    return []

def get_next_difficulty(current_difficulty: str, is_correct: bool) -> str:
    difficulty_map = ["easy", "medium", "hard"]
    try:
        curr_idx = difficulty_map.index(current_difficulty.lower())
    except ValueError:
        curr_idx = 1 # Default to medium
        
    if is_correct:
        next_idx = min(curr_idx + 1, 2)
    else:
        next_idx = max(curr_idx - 1, 0)
        
    return difficulty_map[next_idx]
