import torch
import sounddevice as sd


class TextToSpeech:
    def __init__(self, speaker="xenia", device="cpu"):
        self.device = torch.device(device)
        print("Загрузка Silero TTS...")
        self.model, self.symbols, self.sample_rate, _, self.apply_tts = torch.hub.load(
            repo_or_dir="snakers4/silero-models",
            model="silero_tts",
            language="ru",
            speaker="ru_v3"
        )
        self.model = self.model.to(self.device)
        self.speaker = speaker
        print(f"Silero готов. Голос: {self.speaker}")

    def speak(self, text):
        if not text.strip():
            return
        audio = self.apply_tts(texts=[text], model=self.model,
                               symbol=self.symbols, device=self.device,
                               speaker=self.speaker)[0]
        sd.play(audio.cpu().numpy(), samplerate=self.sample_rate)
        sd.wait()
