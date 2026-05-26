import os
import json
import whisper
import librosa
import numpy as np


AUDIO_PATH = "input/audio.wav"
OUTPUT_DIR = "output"

WORD_JSON = os.path.join(OUTPUT_DIR, "word_timestamps.json")
SENTENCE_JSON = os.path.join(OUTPUT_DIR, "sentences.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

y, sr = librosa.load(AUDIO_PATH, sr=16000, mono=True)

peak = np.max(np.abs(y))
if peak > 0:
    y = y / peak

model = whisper.load_model("base")

result = model.transcribe(
    AUDIO_PATH,
    word_timestamps=True,
    verbose=False
)


word_timestamps = []

for segment in result["segments"]:
    for w in segment.get("words", []):
        word_timestamps.append({
            "word": w["word"].strip(),
            "start": round(w["start"], 3),
            "end": round(w["end"], 3)
        })

with open(WORD_JSON, "w", encoding="utf-8") as f:
    json.dump(word_timestamps, f, indent=2, ensure_ascii=False)


sentences = []
current_words = []

for w in word_timestamps:
    current_words.append(w)

    if w["word"].endswith((".", "!", "?")):
        sentences.append({
            "start": current_words[0]["start"],
            "end": current_words[-1]["end"],
            "text": " ".join(x["word"] for x in current_words)
        })
        current_words = []

if current_words:
    sentences.append({
        "start": current_words[0]["start"],
        "end": current_words[-1]["end"],
        "text": " ".join(x["word"] for x in current_words)
    })

with open(SENTENCE_JSON, "w", encoding="utf-8") as f:
    json.dump(sentences, f, indent=2, ensure_ascii=False)