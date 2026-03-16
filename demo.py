import requests
import json
import time

API_URL = "http://127.0.0.1:8080"

def run_full_test():
    # 1. Ingest
    print("\n--- Testing Ingestion ---")
    file_path = r"e:\peblo\uploads\peblo_pdf_grade3_science_plants_animals.pdf"
    # Create a unique temp name to bypass DB unique constraint for test
    import shutil
    temp_path = file_path.replace(".pdf", f"_{int(time.time())}.pdf")
    shutil.copy(file_path, temp_path)
    
    files = {"file": open(temp_path, "rb")}
    data = {"grade": 3, "subject": "Science", "topic": "Plants"}
    
    resp = requests.post(f"{API_URL}/ingest", files=files, params=data)
    if resp.status_code != 200:
        print(f"Ingest failed: {resp.text}")
        return
    
    source_id = resp.json()["source_id"]
    print(f"Ingested Source ID: {source_id}")

    # 2. Generate Quiz
    print("\n--- Testing Quiz Generation (LLM) ---")
    resp = requests.post(f"{API_URL}/generate-quiz?source_id={source_id}")
    print(f"Generation status: {resp.status_code}")
    print(resp.json())

    # 3. Get Quiz
    print("\n--- Testing Quiz Retrieval ---")
    resp = requests.get(f"{API_URL}/quiz?difficulty=easy")
    questions = resp.json()
    if not questions:
        print("No easy questions found, trying medium...")
        resp = requests.get(f"{API_URL}/quiz?difficulty=medium")
        questions = resp.json()
    
    if questions:
        q = questions[0]
        print(f"Question: {q['question']}")
        print(f"Options: {q['options']}")
        
        # 4. Submit Answer
        print("\n--- Testing Adaptive Submission ---")
        # Let's say the answer is the first option or "True"
        ans = q['options'][0] if q['options'] else "True"
        sub_data = {
            "student_id": "STU_001",
            "question_id": q['id'],
            "selected_answer": ans
        }
        resp = requests.post(f"{API_URL}/submit-answer", json=sub_data)
        print(f"Submission Result: {resp.json()}")
    else:
        print("No questions found in DB.")

if __name__ == "__main__":
    run_full_test()
