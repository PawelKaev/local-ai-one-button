from local_model import LocalModel

print("Загрузка модели...")
model = LocalModel(
    model_path="models/meta-llama-3.1-8b-instruct-hf-q4_k_m.gguf",
    n_ctx=2048,
    n_threads=8,
    n_gpu_layers=-1
)

print("Модель готова! Задайте вопрос.")
response = model.chat(
    messages=[{"role": "user", "content": "Привет! Расскажи, что ты умеешь."}],
    temperature=0.7
)
print(response)
