
CREATE TABLE source_documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename VARCHAR UNIQUE,
    grade INTEGER,
    subject VARCHAR,
    topic VARCHAR
);

CREATE TABLE content_chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chunk_id VARCHAR UNIQUE,
    source_id INTEGER REFERENCES source_documents(id),
    text TEXT,
    grade INTEGER,
    subject VARCHAR,
    topic VARCHAR
);

CREATE TABLE quiz_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_text TEXT,
    question_type VARCHAR,
    options JSON,
    correct_answer VARCHAR,
    difficulty VARCHAR,
    source_chunk_id INTEGER REFERENCES content_chunks(id)
);

CREATE TABLE student_submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id VARCHAR,
    question_id INTEGER REFERENCES quiz_questions(id),
    selected_answer VARCHAR,
    is_correct INTEGER,
    difficulty_at_time VARCHAR
);
