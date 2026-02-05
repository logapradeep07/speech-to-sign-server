# backend/speechtosign/engine.py
# engine.py

ws_clients = []   # ✅ ADD THIS LINE

import os
from fuzzywuzzy import fuzz

# ================= CONFIG =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEO_FOLDER = os.path.join(BASE_DIR, "videos")
FUZZY_THRESHOLD = 85

# Cache video names (no frames, no cv2)
video_words = set()

# ================= LOAD VIDEO NAMES =================
def preload_videos():
    global video_words
    if not os.path.exists(VIDEO_FOLDER):
        os.makedirs(VIDEO_FOLDER)
        print("📁 videos folder created")
        return

    for file in os.listdir(VIDEO_FOLDER):
        if file.endswith(".mp4"):
            word = os.path.splitext(file)[0].lower()
            video_words.add(word)

    print(f"✅ Loaded {len(video_words)} sign words")

# ================= WORD MATCHING =================
def find_best_match(word: str):
    word = word.lower().strip()

    if word in video_words:
        return word

    best_match = None
    best_score = 0

    for v in video_words:
        score = fuzz.partial_ratio(word, v)
        if score > best_score:
            best_score = score
            best_match = v

    if best_score >= FUZZY_THRESHOLD:
        return best_match

    return None

# ================= TEXT → SIGN WORDS =================
def text_to_sign_words(text: str):
    matched = []

    for word in text.split():
        match = find_best_match(word)
        if match:
            matched.append(match)

    return matched

# ================= ENTRY POINT =================
def start_engine():
    preload_videos()
