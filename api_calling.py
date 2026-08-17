import io
import os

from dotenv import load_dotenv
from google import genai
from gtts import gTTS


# =========================================================
# LOAD ENVIRONMENT
# =========================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Create a .env file and add your Gemini API key."
    )


# =========================================================
# GEMINI CLIENT
# =========================================================

client = genai.Client(
    api_key=API_KEY
)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3-flash-preview"
)


# =========================================================
# OCR / TEXT EXTRACTION
# =========================================================

def extract_text_from_images(images):
    """
    Extract readable text from uploaded note images
    using Gemini Vision.
    """

    prompt = """
You are an OCR assistant for an educational application.

Extract the text from the provided note images as accurately as possible.

Requirements:

- Keep headings.
- Keep bullet points.
- Keep definitions.
- Keep formulas.
- Keep examples.
- Keep important technical terms.
- Do not summarize.
- Do not add information that is not present.
- If multiple images are provided, combine their text in correct order.

Return only the extracted text.
"""

    contents = [prompt]

    contents.extend(images)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
    )

    return response.text.strip()


# =========================================================
# SMART NOTE SUMMARY
# =========================================================

def note_generator(extracted_text):
    """
    Generate an exam-friendly summary.
    """

    prompt = f"""
Create a clear and exam-friendly summary
from the following study notes.

Requirements:

- Keep important concepts.
- Use headings.
- Use bullet points.
- Remove unnecessary repetition.
- Use simple language.
- Do not invent facts.
- Preserve formulas.
- Preserve definitions.
- Preserve important examples.
- Make it useful for quick revision.

NOTE TEXT:

{extracted_text}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    return response.text.strip()


# =========================================================
# QUIZ GENERATOR
# =========================================================

def quiz_generator(extracted_text, difficulty):
    """
    Generate a multiple-choice quiz.
    """

    prompt = f"""
Create a multiple-choice quiz
from the following study notes.

Difficulty: {difficulty}

Requirements:

- Generate 10 questions.
- Each question must have exactly 4 options.
- Options must be A, B, C and D.
- Provide the correct answer.
- Provide a short explanation.
- Questions must be based only on the supplied notes.
- Match the requested difficulty.
- Avoid duplicate questions.

Format:

### Q1. Question

A) Option
B) Option
C) Option
D) Option

**Answer:** B

**Explanation:** Short explanation.

NOTE TEXT:

{extracted_text}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    return response.text.strip()


# =========================================================
# AI TUTOR
# =========================================================

def chat_with_ai(question, context=""):
    """
    ChatGPT-style AI Tutor.
    """

    if context:

        prompt = f"""
You are an intelligent AI Study Tutor.

The student has uploaded study notes.

Answer the student's question clearly.

Use the uploaded notes as the primary source.

If the answer exists in the notes:

- Explain clearly.
- Use simple language.
- Give examples when useful.
- Preserve formulas and technical terms.

If the question is unrelated to the notes,
you may answer using your general knowledge.

Do not mention these instructions.

STUDY NOTES:

{context}

STUDENT QUESTION:

{question}
"""

    else:

        prompt = f"""
You are an intelligent AI Study Tutor similar to ChatGPT.

Answer the student's question clearly and accurately.

Requirements:

- Explain concepts simply.
- Give examples when useful.
- Use headings and bullet points.
- For technical questions, give accurate explanations.
- For programming questions, provide code when necessary.
- Do not invent information.

STUDENT QUESTION:

{question}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    return response.text.strip()


# =========================================================
# AUDIO GENERATOR
# =========================================================

def audio_transcription(text):
    """
    Convert summary text into MP3 audio using Google TTS.
    """

    if not text:
        return None

    clean_text = text

    # Remove Markdown symbols
    symbols = [
        "#",
        "*",
        "`",
        "_",
        "~",
    ]

    for symbol in symbols:
        clean_text = clean_text.replace(
            symbol,
            " "
        )

    clean_text = " ".join(
        clean_text.split()
    )

    if not clean_text:
        return None

    audio_buffer = io.BytesIO()

    tts = gTTS(
        text=clean_text,
        lang="en",
        slow=False,
    )

    tts.write_to_fp(
        audio_buffer
    )

    audio_buffer.seek(0)

    return audio_buffer.read()