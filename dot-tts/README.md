# Dot TTS

Lokale Sprachausgabe mit **Supertonic 3 / M4** für Deutsch und Englisch. Die Spracherkennung hier bestimmt die Sprache des Antworttexts. Für gesprochene Eingaben benötigt Dot weiterhin seine separate Spracherkennung, etwa Whisper.

- **CLI** für WAV-Dateien, Skripte und OpenClaw
- **HTTP-Dienst** für wiederholte Antworten mit bereits geladenem Modell
- **Ohne Internet nach der Einrichtung**. Bei mehrdeutigen Kurztexten wie Zahlen fällt die Erkennung auf Deutsch zurück. Die Sprache kann pro Aufruf mit `de` oder `en` vorgegeben werden.

## Installation

`uv` und Python 3.12 werden benötigt. Die Befehle funktionieren in einer Shell unter Linux und in PowerShell unter Windows.

```sh
git clone https://github.com/LukeX2010/Home-Server.git
cd Home-Server/dot-tts
uv sync --locked --python 3.12
uv run --locked dot-tts setup
```

Der letzte Befehl lädt das Modell einmalig in den Supertonic-Cache des ausführenden Benutzers (standardmäßig `~/.cache/supertonic3`, ungefähr 400 MB). Ein Schlüssel oder ein Konto ist dafür nicht nötig. Führe diesen Schritt unter dem Benutzer aus, der später den Dienst startet.

## Sprachtest

Beide Aufrufe lassen die Sprache automatisch erkennen. Die CLI meldet zuerst `de`, dann `en`.

```sh
uv run --offline --locked dot-tts speak --text "Alles klar. Ich dimme das Licht." --output dot-de.wav
uv run --offline --locked dot-tts speak --text "Sure. I'll dim the light." --output dot-en.wav
```

Zum Erzwingen einer Sprache dient `--lang de` oder `--lang en`. Die Erkennung wählt eine Sprache für die jeweilige Anfrage. Schicke bei längeren Texten mit Sprachwechsel die deutschen und englischen Abschnitte getrennt.

## Dauerbetrieb und API

```sh
uv run --offline --locked dot-tts serve
```

Der Dienst lauscht standardmäßig nur am eigenen Rechner auf `127.0.0.1:7788`. `GET /health` meldet Modell und Stimme, sobald das Modell geladen ist. Unter `/docs` liegt die API-Dokumentation.

```sh
curl -fsS http://127.0.0.1:7788/health
uv run --offline --locked dot-tts speak --server http://127.0.0.1:7788 --text "Your timer is ready." --output dot-server.wav
```

`POST /v1/tts` erwartet JSON mit `text` und optional `lang` (`auto`, `de` oder `en`). Die Antwort ist eine WAV-Datei. Im Header `X-Dot-Language` steht die gewählte Sprache.

```sh
curl -fsS http://127.0.0.1:7788/v1/tts \
  -H 'Content-Type: application/json' \
  --data '{"text":"Das Licht ist jetzt aus."}' \
  --output antwort.wav
```

Unter PowerShell steht dafür `curl.exe` zur Verfügung. Der Dienst puffert eine WAV-Antwort vollständig. Die Reaktionszeit für Dot lässt sich auf dem Zielserver vom Ende der Frage bis zum ersten hörbaren Wort messen.

## OpenClaw

Starte Dot TTS zuerst. Ergänze dann den folgenden Abschnitt in der bestehenden OpenClaw-Konfiguration. Ersetzt werden müssen der absolute ausführbare Pfad und, falls nötig, die Adresse des Sprachdiensts.

```json
{
  "tts": {
    "auto": "inbound",
    "provider": "tts-local-cli",
    "providers": {
      "tts-local-cli": {
        "command": "/home/DEIN-BENUTZER/Home-Server/dot-tts/.venv/bin/dot-tts",
        "args": [
          "speak",
          "--server", "http://127.0.0.1:7788",
          "--text={{Text}}",
          "--output={{OutputPath}}"
        ],
        "outputFormat": "wav",
        "timeoutMs": 120000
      }
    }
  }
}
```

Unter Windows liegt die CLI unter `.venv\Scripts\dot-tts.exe`. Bei einem OpenClaw-Gateway in einem Container muss die Adresse aus diesem Container erreichbar sein. Teste in OpenClaw mit `/tts status` und `/tts audio Das Licht ist aus.`. `auto: "inbound"` gibt Audio bei einer eingehenden Sprachnachricht aus. Für WhatsApp-Sprachnachrichten braucht der Gateway-Host `ffmpeg` zur WAV-Konvertierung. [OpenClaw TTS-Konfiguration](https://docs.openclaw.ai/tools/tts/configuration)

## Linux-Autostart mit systemd

Die Unit verwendet `~/Home-Server/dot-tts` als Arbeitsordner. Passe `WorkingDirectory` und `ExecStart` an, wenn das Repo woanders liegt. Führe die folgenden Befehle aus dem Ordner `dot-tts` und als Benutzer des Diensts aus.

```sh
install -Dm644 deploy/dot-tts.service "$HOME/.config/systemd/user/dot-tts.service"
systemctl --user daemon-reload
systemctl --user enable --now dot-tts.service
systemctl --user status dot-tts.service
```

Damit der User-Dienst beim Start des Servers auch ohne Anmeldung läuft, aktiviere auf dem Server Linger für den Dienstbenutzer mit `loginctl enable-linger "$USER"`. Prüfe die Logs mit `journalctl --user -u dot-tts.service -n 50`. Nach einem Update mit `git pull` und `uv sync --locked` starte den Dienst mit `systemctl --user restart dot-tts.service` neu.

## Prüfen

```sh
uv run --offline --locked python -m unittest discover -s tests
```

[Supertonic 3 und Modelllizenz](https://huggingface.co/Supertone/supertonic-3) · [Lingua-Spracherkennung](https://github.com/pemistahl/lingua-py)
