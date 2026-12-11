from typing import Annotated

from fastapi import FastAPI, Response
from pydantic import BaseModel, StringConstraints

from .engine import MODEL, VOICE, LanguageSelection, SpeechEngine


class SpeechRequest(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    lang: LanguageSelection = "auto"


def create_app(engine: SpeechEngine) -> FastAPI:
    app = FastAPI(title="Dot TTS")

    @app.get("/health")
    async def health():
        return {"status": "ready", "model": MODEL, "voice": VOICE}

    @app.post("/v1/tts", response_class=Response)
    def speak(request: SpeechRequest):
        audio, language = engine.synthesize(request.text, request.lang)
        return Response(audio, media_type="audio/wav", headers={"X-Dot-Language": language})

    return app
