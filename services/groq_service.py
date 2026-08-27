import os
from groq import Groq
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

_groq_client = None


def get_groq_client():
    global _groq_client
    if _groq_client is not None:
        return _groq_client

    if not GROQ_API_KEY or "your_groq" in GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is missing or invalid in Backend/.env")
    _groq_client = Groq(api_key=GROQ_API_KEY)
    return _groq_client


def ask_agronomy_question(question: str, lang: str = "en", context: str = None) -> str:
    """
    Sends the user's question to Groq LLM and returns the agronomist response.
    """
    client = get_groq_client()
    
    lang_names = {
        "en": "English",
        "hi": "Hindi",
        "mr": "Marathi"
    }
    lang_name = lang_names.get(lang, lang)

    system_prompt = (
        f"You are an expert AI Agronomist and farming assistant for the FARM application. "
        f"Provide practical, concise, and highly effective advice for farmers. "
        f"IMPORTANT: You MUST respond entirely in {lang_name}. "
    )
    
    if context:
        system_prompt += f"\nFarm Context: {context}"

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            model="openai/gpt-oss-120b",
            temperature=0.3,
            max_tokens=1024,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        # Fallback to 20b model if 120b has high load
        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                model="openai/gpt-oss-20b",
                temperature=0.3,
                max_tokens=1024,
            )
            return chat_completion.choices[0].message.content
        except Exception as e2:
            raise HTTPException(status_code=500, detail=f"Failed to generate AI response: {str(e2)}")


def transcribe_audio(file_bytes: bytes, filename: str = "audio.m4a", lang: str = None) -> str:
    """
    Transcribes farmer speech audio to text using Groq Whisper.
    Supports Marathi ('mr'), Hindi ('hi'), English ('en'), or auto-detection.
    """
    client = get_groq_client()
    
    # Map language code for Whisper if valid
    whisper_lang = lang if lang in ["en", "hi", "mr"] else None

    try:
        transcription = client.audio.transcriptions.create(
            file=(filename, file_bytes),
            model="whisper-large-v3-turbo",
            language=whisper_lang,
            response_format="json",
            temperature=0.0
        )
        return transcription.text.strip()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to transcribe voice: {str(e)}")
