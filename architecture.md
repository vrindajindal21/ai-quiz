# Technical Architecture: Peblo Quiz Engine

## 1. System Design Philosophy
The Peblo engine is built on the principle of **"Atomic Learning Units"**. Instead of processing a document as a whole, we treat it as a collection of linked data points. This allows for precise assessment and personalized learning paths.

## 2. The Data Pipeline

### Step A: Ingestion & Decomposition
- **Extractor**: `PyMuPDF` parses structural elements from the PDF.
- **Granular Chunking**: We implement a sentence-aware chunking strategy. Each chunk is assigned a unique `chunk_id`, which serves as the "source of truth" for future questions.

### Step B: AI Generation (Gemini)
- **Context Loading**: The LLM is provided with a specific chunk + its metadata (grade, subject).
- **Structured Output**: We use few-shot prompting to force the LLM into returning strictly formatted JSON.
- **Question Diversity**: The engine enforces a mix of MCQs, T/F, and Fill-in-the-blank to test different cognitive levels.

### Step C: Persistent Storage
- **Schema Design**:
    - `SourceDocument`: Root metadata.
    - `ContentChunk`: Linked to `SourceDocument`.
    - `QuizQuestion`: Linked to `ContentChunk` (1:N relationship).
    - `StudentSubmission`: Linked to `QuizQuestion` (1:N relationship).

## 3. Adaptive Difficulty Logic
The adaptive engine uses a simple state machine:
- **Baseline**: Medium.
- **Transitions**:
    - **Performance > Threshold**: Increase `difficulty_level`.
    - **Performance < Threshold**: Decrease `difficulty_level`.
- **Implementation**: The logic is encapsulated in the `QuizService` to allow for future integration of more complex Bayesian Knowledge Tracing (BKT) models.

## 4. Traceability Implementation
In the database, every `QuizQuestion` has a mandatory `source_chunk_id`. This allows the UI to:
1. Provide "Source Reference" links for incorrect answers.
2. Show students exactly which paragraph in their textbook they need to re-read.
