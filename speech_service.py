from vosk import Model, KaldiRecognizer
import json
import os


class SpeechService:
    def __init__(self):
        self.model_path = "model/vosk-model-small-en-us-0.15"

        if not os.path.exists(self.model_path):
            raise RuntimeError("❌ Vosk model not found")

        print("🔊 Loading Vosk model...")
        self.model = Model(self.model_path)
        self.recognizer = KaldiRecognizer(self.model, 16000)
        print("✅ Vosk ready")

    def process_audio(self, audio_bytes: bytes):
        if self.recognizer.AcceptWaveform(audio_bytes):
            result = json.loads(self.recognizer.Result())
            return result.get("text", "")
        return None