from speech_recognition import SpeechRecognizer
from speech_synthesis import TextToSpeech
from local_model import LocalModel


class VoiceAssistant:
    def __init__(self, model: LocalModel, whisper_size="tiny", tts_speaker="xenia"):
        self.model = model
        print("Загрузка распознавания речи...")
        self.recognizer = SpeechRecognizer(model_size=whisper_size)
        print("Загрузка синтеза речи...")
        self.tts = TextToSpeech(speaker=tts_speaker)
        print("Голосовой ассистент готов.\n")

    def listen(self):
        text = self.recognizer.recognize_speech()
        if text:
            print(f"Вы: {text}")
        return text

    def respond(self, text):
        print("Думаю...", end="", flush=True)
        response = self.model.chat(
            messages=[{"role": "user", "content": text}],
            temperature=0.7
        )
        print(f"\rАссистент: {response}")
        self.tts.speak(response)

    def run(self):
        print("=" * 50)
        print("Голосовой ассистент запущен. Нажмите Enter для начала.")
        print("Скажите 'выход' для завершения.\n")
        try:
            while True:
                input()
                text = self.listen()
                if text:
                    if text.lower() in ["выход", "пока", "завершить"]:
                        self.tts.speak("До свидания!")
                        break
                    self.respond(text)
        except KeyboardInterrupt:
            print("\nЗавершение работы...")
