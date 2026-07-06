import queue
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.01
SILENCE_DURATION = 1.5
MAX_RECORD_SECONDS = 30


class SpeechRecognizer:
    def __init__(self, model_size="tiny", device="cpu"):
        print(f"Загрузка Whisper ({model_size})...")
        self.model = WhisperModel(model_size, device=device, compute_type="int8")
        print("Whisper готов.")

    def record_until_silence(self):
        q = queue.Queue()
        chunks = []

        def callback(indata, frames, time, status):
            if status:
                print(f"Warning: {status}")
            q.put(indata.copy())

        print("Слушаю... (говорите)")
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1,
                            callback=callback, dtype=np.float32):
            silence_start = None
            while True:
                chunk = q.get()
                chunks.append(chunk)
                vol = np.abs(chunk).mean()
                if vol < SILENCE_THRESHOLD:
                    if silence_start is None:
                        silence_start = len(chunks) * chunk.shape[0] / SAMPLE_RATE
                    elif (len(chunks) * chunk.shape[0] / SAMPLE_RATE) - silence_start >= SILENCE_DURATION:
                        print("Тишина, завершаю запись.")
                        break
                else:
                    silence_start = None
                if len(chunks) * chunk.shape[0] / SAMPLE_RATE >= MAX_RECORD_SECONDS:
                    print("Лимит записи.")
                    break
        return np.concatenate(chunks, axis=0).flatten()

    def transcribe(self, audio):
        segments, _ = self.model.transcribe(audio, language="ru", beam_size=5)
        return " ".join(seg.text for seg in segments).strip()

    def recognize_speech(self):
        audio = self.record_until_silence()
        if audio is None or len(audio) == 0:
            return ""
        return self.transcribe(audio)
