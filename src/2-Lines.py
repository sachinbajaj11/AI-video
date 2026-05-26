import os
import json
import whisper

# =========================
# CONFIG
# =========================
AUDIO_PATH = "input/audio.wav"
OUTPUT_DIR = "output"
WORD_JSON = os.path.join(OUTPUT_DIR, "word_timestamps.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Transcribing -------------------->")

# =========================
# WHISPER TRANSCRIPTION
# =========================
model = whisper.load_model("base")

result = model.transcribe(
    AUDIO_PATH,
    word_timestamps=True,
    verbose=False
)

words = []
for seg in result["segments"]:
    for w in seg.get("words", []):
        words.append({
            "word": w["word"].strip(),
            "start": round(w["start"], 3),
            "end": round(w["end"], 3)
        })

with open(WORD_JSON, "w", encoding="utf-8") as f:
    json.dump(words, f, indent=2)

print(f"Done. {len(words)} words saved to {WORD_JSON}")