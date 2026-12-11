from functools import cache
from io import BytesIO
from threading import Lock
from typing import Literal

import soundfile
from lingua import Language, LanguageDetectorBuilder
from supertonic import TTS

LanguageCode = Literal["de", "en"]
LanguageSelection = Literal["auto", "de", "en"]
MODEL = "supertonic-3"
VOICE = "M4"


@cache
def language_detector():
    return (
        LanguageDetectorBuilder.from_languages(Language.GERMAN, Language.ENGLISH)
        .with_minimum_relative_distance(0.10)
        .build()
    )


def choose_language(text: str, language: LanguageSelection = "auto") -> LanguageCode:
    if language != "auto":
        return language
    if language_detector().detect_language_of(text) == Language.ENGLISH:
        return "en"
    return "de"


class SpeechEngine:
    def __init__(self, *, download: bool = False):
        self.model = TTS(
            model=MODEL,
            auto_download=download,
            intra_op_num_threads=4,
            inter_op_num_threads=1,
        )
        self.style = self.model.get_voice_style(VOICE)
        self.lock = Lock()

    def synthesize(
        self, text: str, language: LanguageSelection = "auto"
    ) -> tuple[bytes, LanguageCode]:
        text = text.strip()
        if not text:
            raise ValueError("Text must contain at least one non-whitespace character.")

        selected = choose_language(text, language)
        with self.lock:
            audio, duration = self.model.synthesize(
                text, self.style, lang=selected, total_steps=8, speed=1.0
            )

        sample_rate = self.model.sample_rate
        frames = round(float(duration.item()) * sample_rate)
        with BytesIO() as output:
            soundfile.write(
                output, audio.reshape(-1)[:frames], sample_rate, format="WAV", subtype="PCM_16"
            )
            return output.getvalue(), selected
