# Home Server

## Dot TTS einrichten

Die vollständige Anleitung und die Start- und Prüfkommandos stehen in [dot-tts/README.md](dot-tts/README.md). Der Dienst nutzt **Supertonic 3 mit M4**, spricht **Deutsch und Englisch** und läuft nach dem Setup ohne Internet. Behalte M4 bei, wenn du den Server einrichtest.

1. Kläre vor der Installation, auf welchem Rechner OpenClaw läuft und unter welchem Benutzer der Sprachdienst laufen soll. Der systemd-User-Dienst geht von Linux und einem Checkout unter `~/Home-Server` aus. Passe die Pfade an, wenn der Checkout woanders liegt.
2. Installiere Python 3.12 und `uv`, führe im Ordner `dot-tts` zuerst `uv sync --locked --python 3.12` und dann `uv run --locked dot-tts setup` aus. Der Modell-Cache gehört zum Benutzer des Sprachdiensts.
3. Erzeuge zwei WAV-Proben, je eine auf Deutsch und Englisch, ohne die Sprache vorzugeben. Die CLI muss bei den Beispielsätzen `de` und `en` ausgeben. Prüfe danach den dauerhaft gestarteten Dienst über `/health` und die API einmal in beiden Sprachen.
4. Übernimm die OpenClaw-Konfiguration aus der Anleitung in die vorhandene Konfiguration. Verwende den absoluten CLI-Pfad und die Adresse des bereits gestarteten Dot-TTS-Diensts. OpenClaw soll die Sprachwahl normalerweise der Erkennung überlassen.
5. Prüfe den tatsächlichen Ausgabeweg, zum Beispiel die Bluetooth-Anlage oder eine Sprachnachricht. Nach der Autostart-Einrichtung prüfe den Dienst erneut nach einem Neustart. Halte den Host, die aktivierte Dienst- und OpenClaw-Konfiguration sowie die Testergebnisse fest.

Code liegt in `dot-tts/src/dot_tts`. Die Tests für die Sprachwahl laufen in `dot-tts` mit `uv run --offline --locked python -m unittest discover -s tests`. Modellgewichte, erzeugte WAV-Dateien, private Aufnahmen und Zugangsdaten gehören nicht ins Git-Repo.
