from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
from schemas.chat_schema import ChatInput, ChatResponse, VoiceQueryResponse
from services.groq_service import ask_agronomy_question, transcribe_audio
from services.supabase_service import save_chat_record

router = APIRouter(prefix="/ask", tags=["AI Chat & Voice"])


@router.post("", response_model=ChatResponse, summary="Ask AI Agronomist (Text)")
def ask_question(data: ChatInput):
    """
    Send a text question to the Groq LLM.
    Supports multilingual answers ('en', 'hi', 'mr').
    Optionally logs conversation to Supabase chat_history if user_id is provided.
    """
    answer = ask_agronomy_question(
        question=data.question,
        lang=data.lang,
        context=data.context
    )
    
    if data.user_id:
        try:
            save_chat_record(
                user_id=data.user_id,
                message=data.question,
                response=answer,
                language=data.lang
            )
        except Exception as e:
            print(f"Warning: Failed to save chat history: {e}")

    return ChatResponse(answer=answer, language=data.lang)


@router.post("/voice", response_model=VoiceQueryResponse, summary="Ask AI Agronomist (Voice / Speech-to-Text)")
async def ask_voice_question(
    audio: UploadFile = File(..., description="Audio recording (.m4a, .mp3, .wav, .webm, .ogg)"),
    lang: str = Form("mr", description="Language preference ('mr', 'hi', 'en')"),
    context: Optional[str] = Form(None, description="Optional farm context"),
    user_id: Optional[str] = Form(None, description="Optional user UUID for history tracking"),
):
    """
    1. Transcribes farmer voice audio using Groq Whisper.
    2. Sends the transcribed text to Groq AI Agronomist.
    3. Returns both the recognized text and AI advice.
    """
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file uploaded")

    filename = audio.filename or "voice_query.m4a"
    
    # 1. Speech to Text
    transcribed_text = transcribe_audio(
        file_bytes=audio_bytes,
        filename=filename,
        lang=lang
    )

    if not transcribed_text:
        raise HTTPException(status_code=400, detail="Could not understand audio, please speak clearly.")

    # 2. Agronomy AI Answer
    answer = ask_agronomy_question(
        question=transcribed_text,
        lang=lang,
        context=context
    )

    # 3. Log to Supabase if user_id provided
    if user_id:
        try:
            save_chat_record(
                user_id=user_id,
                message=transcribed_text,
                response=answer,
                language=lang
            )
        except Exception as e:
            print(f"Warning: Failed to save voice chat history: {e}")

    return VoiceQueryResponse(
        transcribed_question=transcribed_text,
        answer=answer,
        language=lang
    )


@router.post("/transcribe", summary="Transcribe Speech to Text Only")
async def transcribe_only(
    audio: UploadFile = File(..., description="Audio recording"),
    lang: Optional[str] = Form(None, description="Language code ('mr', 'hi', 'en') or auto-detect")
):
    """
    Transcribes audio into text without generating an LLM response.
    """
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file uploaded")

    filename = audio.filename or "audio.m4a"
    text = transcribe_audio(file_bytes=audio_bytes, filename=filename, lang=lang)
    return {"text": text}
