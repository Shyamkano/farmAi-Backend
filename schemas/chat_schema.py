from pydantic import BaseModel, Field
from typing import Optional


class ChatInput(BaseModel):
    question: str = Field(..., description="The farmer's question")
    lang: str = Field("en", description="Preferred language code ('en', 'hi', 'mr')")
    context: Optional[str] = Field(None, description="Optional extra farm context")
    user_id: Optional[str] = Field(None, description="Optional Supabase user UUID to save chat history")


class ChatResponse(BaseModel):
    answer: str
    language: str


class VoiceQueryResponse(BaseModel):
    transcribed_question: str = Field(..., description="The text transcribed from farmer's voice")
    answer: str = Field(..., description="The AI Agronomist advice response")
    language: str
