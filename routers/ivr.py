from fastapi import APIRouter, Request, Response
from services.groq_service import ask_agronomy_question
import urllib.parse

try:
    from twilio.twiml.voice_response import VoiceResponse, Gather
    HAS_TWILIO = True
except ImportError:
    VoiceResponse = None
    Gather = None
    HAS_TWILIO = False

router = APIRouter(prefix="/ivr", tags=["IVR Phone Call Support"])


GREETING_PROMPTS = {
    "mr": "नमस्कार! फार्म एआय मध्ये आपले स्वागत आहे. कृपया बीप नंतर आपला शेतीविषयक प्रश्न बोला.",
    "hi": "नमस्ते! फार्म एआई में आपका स्वागत है। कृपया बीप के बाद अपना कृषि प्रश्न पूछें।",
    "en": "Hello! Welcome to FARM AI. Please ask your agricultural question after the beep."
}

VOICE_CONFIGS = {
    "mr": {"language": "mr-IN", "voice": "Polly.Aditi"},
    "hi": {"language": "hi-IN", "voice": "Polly.Aditi"},
    "en": {"language": "en-IN", "voice": "Polly.Raveena"}
}


@router.post("/incoming", summary="Twilio Incoming Call Webhook")
async def ivr_incoming(request: Request, lang: str = "mr"):
    """
    Twilio hits this webhook when a farmer dials the IVR phone number.
    Greets the farmer and listens for their speech input.
    """
    if not HAS_TWILIO:
        return Response(content="<Response><Say>IVR service initializing</Say></Response>", media_type="application/xml")
    
    vr = VoiceResponse()
    
    # 1. Select language prompt
    lang_code = lang if lang in GREETING_PROMPTS else "mr"
    greeting = GREETING_PROMPTS[lang_code]
    voice_cfg = VOICE_CONFIGS[lang_code]

    # 2. Gather speech input from caller
    action_url = f"/ivr/handle-response?lang={lang_code}"
    
    gather = Gather(
        input="speech",
        action=action_url,
        method="POST",
        speech_timeout="auto",
        language=voice_cfg["language"],
        timeout=5
    )
    gather.say(greeting, language=voice_cfg["language"], voice=voice_cfg["voice"])
    vr.append(gather)

    # Fallback if no speech was detected
    vr.redirect("/ivr/incoming?lang=" + lang_code)

    return Response(content=str(vr), media_type="application/xml")


@router.post("/handle-response", summary="Twilio Speech Processing Webhook")
async def ivr_handle_response(request: Request, lang: str = "mr"):
    """
    Twilio sends the recognized SpeechResult to this webhook.
    Backend queries Groq AI and speaks the answer back to the farmer.
    """
    form_data = await request.form()
    speech_result = form_data.get("SpeechResult")
    caller_phone = form_data.get("From", "Unknown")

    lang_code = lang if lang in GREETING_PROMPTS else "mr"
    voice_cfg = VOICE_CONFIGS[lang_code]

    vr = VoiceResponse()

    if not speech_result:
        # Prompt to retry if empty
        retry_msg = {
            "mr": "आम्हाला आपला आवाज ऐकू आला नाही. कृपया पुन्हा बोला.",
            "hi": "हम आपकी आवाज़ नहीं सुन पाए। कृपया पुनः बोलें।",
            "en": "We did not catch that. Please speak again."
        }.get(lang_code, "Please try again.")
        
        vr.say(retry_msg, language=voice_cfg["language"], voice=voice_cfg["voice"])
        vr.redirect(f"/ivr/incoming?lang={lang_code}")
        return Response(content=str(vr), media_type="application/xml")

    # Generate AI answer via Groq LLM
    try:
        ai_answer = ask_agronomy_question(
            question=speech_result,
            lang=lang_code,
            context=f"Phone caller: {caller_phone}"
        )
        
        # Clean up markdown formatting (stars, hashes) for natural voice speaking
        clean_text = ai_answer.replace("*", "").replace("#", "").replace("|", " ")

        # Speak answer back to the caller
        vr.say(clean_text, language=voice_cfg["language"], voice=voice_cfg["voice"])
        
        # Ask if they have another question
        continue_prompt = {
            "mr": "आपल्याकडे आणखी काही प्रश्न असल्यास बोला, किंवा कॉल समाप्त करा.",
            "hi": "यदि आपका कोई और प्रश्न है तो बोलें, या कॉल समाप्त करें।",
            "en": "If you have another question please speak, or disconnect the call."
        }.get(lang_code, "Ask another question or hang up.")

        gather = Gather(
            input="speech",
            action=f"/ivr/handle-response?lang={lang_code}",
            method="POST",
            speech_timeout="auto",
            language=voice_cfg["language"]
        )
        gather.say(continue_prompt, language=voice_cfg["language"], voice=voice_cfg["voice"])
        vr.append(gather)

    except Exception as e:
        error_msg = "तात्पुरती तांत्रिक अडचण आली आहे. कृपया थोड्या वेळाने प्रयत्न करा." if lang_code == "mr" else "Technical error. Please try again."
        vr.say(error_msg, language=voice_cfg["language"], voice=voice_cfg["voice"])

    return Response(content=str(vr), media_type="application/xml")
