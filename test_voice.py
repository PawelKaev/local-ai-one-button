from local_model import LocalModel
from voice_assistant import VoiceAssistant

print("Загрузка языковой модели...")
model = LocalModel(
    model_path="models/meta-llama-3.1-8b-instruct-hf-q4_k_m.gguf",
    n_ctx=2048, n_threads=8, n_gpu_layers=-1
)

assistant = VoiceAssistant(model, whisper_size="tiny", tts_speaker="xenia")
assistant.run()
