import argparse
import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import ProxyHandler, Request, build_opener


def request_audio(server: str, text: str, language: str) -> tuple[bytes, str]:
    body = json.dumps({"text": text, "lang": language}).encode("utf-8")
    request = Request(
        f"{server.rstrip('/')}/v1/tts", body, {"Content-Type": "application/json"}
    )
    opener = build_opener(ProxyHandler({}))
    with opener.open(request, timeout=120) as response:
        return response.read(), response.headers["X-Dot-Language"]


def write_audio(path: Path, audio: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as pending:
        temporary = Path(pending.name)
    try:
        temporary.write_bytes(audio)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate local speech in Dot's M4 voice.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="Download and check the Supertonic 3 model.")
    speak = commands.add_parser("speak", help="Synthesize speech to a WAV file.")
    speak.add_argument("--text", required=True)
    speak.add_argument("--output", required=True, type=Path)
    speak.add_argument("--lang", choices=("auto", "de", "en"), default="auto")
    speak.add_argument("--server", help="Use a running Dot TTS HTTP service.")
    serve = commands.add_parser("serve", help="Keep the model loaded in a local HTTP service.")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=7788)
    args = parser.parse_args()
    if args.command == "speak" and not args.text.strip():
        parser.error("--text must contain at least one non-whitespace character.")

    try:
        if args.command == "speak" and args.server:
            audio, language = request_audio(args.server, args.text, args.lang)
        else:
            from .engine import SpeechEngine

            engine = SpeechEngine(download=args.command == "setup")
            if args.command == "setup":
                print("Supertonic 3 / M4 is ready.")
                return 0
            if args.command == "serve":
                from uvicorn import run
                from .server import create_app

                run(create_app(engine), host=args.host, port=args.port)
                return 0
            audio, language = engine.synthesize(args.text, args.lang)

        write_audio(args.output, audio)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Dot TTS: {error}", file=sys.stderr)
        return 1

    print(f"{language}: {args.output}")
    return 0
