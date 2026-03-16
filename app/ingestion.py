import fitz
import re
from typing import List, Dict
import uuid

def extract_text_from_pdf(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def clean_text(text: str) -> str:
    # Basic cleaning: remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def chunk_content(text: str, source_id: str, metadata: Dict) -> List[Dict]:
    # Simple chunking by sentence or fixed length for now
    # In a real app, we'd use LangChain's RecursiveCharacterTextSplitter
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = ""
    chunk_count = 1
    
    for sentence in sentences:
        if len(current_chunk) + len(sentence) < 1000:
            current_chunk += " " + sentence
        else:
            chunks.append({
                "chunk_id": f"{source_id}_CH_{chunk_count:02d}",
                "text": current_chunk.strip(),
                "grade": metadata.get("grade", 0),
                "subject": metadata.get("subject", "Unknown"),
                "topic": metadata.get("topic", "General")
            })
            current_chunk = sentence
            chunk_count += 1
            
    if current_chunk:
        chunks.append({
            "chunk_id": f"{source_id}_CH_{chunk_count:02d}",
            "text": current_chunk.strip(),
            "grade": metadata.get("grade", 0),
            "subject": metadata.get("subject", "Unknown"),
            "topic": metadata.get("topic", "General")
        })
        
    return chunks
