# roblox-boxsack-short

„In this town, we all live inside a giant punching bag." Ein 61-Sekunden-Short (9:16) im Roblox-Look, komplett per Python-Code gebaut: Welt, Figuren, Bewegung, Musik und Effekte.

- `STYLE.md`: Analyse der drei Vorbild-Creator
- `REVISIONS.md`: was in welcher Runde geändert wurde
- `src/`: `sets.py` (Welt), `shots.py` (50 Einstellungen), `voice.py` und `huss.py` (Stimme und HUSS), `audio.py` (Musik, Effekte, Mix), `render.py` und `post.py` (Bild, Untertitel, fertiges MP4)

## Bauen
```
pip install bpy kokoro-onnx pocketsphinx soundfile scipy opencv-python-headless pillow fonttools brotli   # Python 3.13, dazu ffmpeg
# Nur für eine neue Stimme: kokoro-v1.0.onnx und voices-v1.0.bin (Releases von thewh1teagle/kokoro-onnx) nach models/
python3 src/voice.py && python3 src/audio.py
src/runbg.sh out/final 1 720 1280 12 3        # Bilder rendern, kann jederzeit fortgesetzt werden
python3 src/post.py out/final out/short.mp4
```
