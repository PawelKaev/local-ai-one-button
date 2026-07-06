from speech_recognition import SpeechRecognizer

print("Загрузка Whisper...")
rec = SpeechRecognizer(model_size="tiny")

print("\nНажмите Enter и скажите что-нибудь...")
input()
text = rec.recognize_speech()
print(f"Распознано: {text}")
