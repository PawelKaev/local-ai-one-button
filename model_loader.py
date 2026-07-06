import os, sys
from pathlib import Path
from huggingface_hub import hf_hub_download
from tqdm import tqdm

def download_model(repo_id="leafspark/Meta-Llama-3.1-8B-Instruct-hf-Q4_K_M-GGUF",
                   filename="meta-llama-3.1-8b-instruct-hf-q4_k_m.gguf",
                   model_dir="./models"):
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    local_path = Path(model_dir) / filename
    if local_path.exists():
        print(f"Модель уже загружена: {local_path}")
        return str(local_path.resolve())
    print(f"Загрузка {filename} (~5 ГБ)...")
    try:
        downloaded = hf_hub_download(
            repo_id=repo_id, 
            filename=filename,
            local_dir=model_dir,
            resume_download=True
        )
        print(f"Загружена: {downloaded}")
        return downloaded
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    download_model()
