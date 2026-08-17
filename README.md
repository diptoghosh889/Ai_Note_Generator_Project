# AI-Based Note Summary and Quiz Generator System

A Streamlit educational application that accepts up to 3 note images and generates:

- AI-extracted text
- AI-generated note summary
- Audio revision material
- Easy / Medium / Hard MCQ quizzes
- User registration, login and profile management

## Technology

- Python
- Streamlit
- Google Gemini API
- Pillow
- Google Text-to-Speech (gTTS)
- SQLite
- python-dotenv

## Project Structure

```text
ai_note_summary_quiz_generator/
│
├── app.py
├── api_calling.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

### 1. Create virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install packages

```bash
pip install -r requirements.txt
```

### 3. Create `.env`

Copy `.env.example` to `.env` and put your Gemini API key:

```env
GEMINI_API_KEY=your_real_api_key
GEMINI_MODEL=gemini-3-flash-preview
```

### 4. Run

```bash
streamlit run app.py
```

## Workflow

```text
User Login
   ↓
Upload Note Images
   ↓
Image Validation
   ↓
Gemini Vision Text Extraction
   ↓
AI Summary
   ↓
Audio Generation
   ↓
Select Quiz Difficulty
   ↓
AI Quiz Generation
   ↓
Display Results
```

## Important Note

The implementation uses Gemini's multimodal vision capability for OCR-style text extraction. If the final academic architecture requires a dedicated OCR engine such as Tesseract, an OCR module can be added later.
