import tkinter as tk
import os
import re
import sys
import base64
from gui import AppGUI
from local_model import LocalModel

def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def clean_thinking(text):
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
    text = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL)
    text = re.sub(r'<thought>.*?</thought>', '', text, flags=re.DOTALL)
    text = re.sub(r'```thinking.*?```', '', text, flags=re.DOTALL)
    return text.strip()

root = tk.Tk()
gui = AppGUI(root)

print('Загрузка основной модели Qwen 3 32B...')
model = LocalModel(
    model_path=resource_path('models/Qwen_Qwen3-32B-Q4_K_M.gguf'),
    n_ctx=4096, n_threads=12, n_gpu_layers=-1
)
print('Основная модель готова')

print('Загрузка модели перевода HY-MT1.5-7B Q5...')
translator_model = LocalModel(
    model_path=resource_path('models/HY-MT1.5-7B.Q5_K_M.gguf'),
    n_ctx=2048, n_threads=12, n_gpu_layers=-1
)
print('Модель перевода готова')

print('GLM-OCR будет использоваться через Ollama API')

def load_folder(folder):
    texts = []
    path = resource_path(folder)
    if os.path.exists(path):
        for fn in os.listdir(path):
            if fn.endswith('.md') or fn.endswith('.txt'):
                with open(os.path.join(path, fn), 'r', encoding='utf-8') as f:
                    texts.append(f.read())
    return '\n\n'.join(texts)

recipes_db = load_folder('recipes')
study_db = load_folder('study_materials')
medical_db = load_folder('medical_knowledge')
therapy_db = load_folder('therapy_knowledge')
print('Базы знаний загружены')

def on_chat(text):
    sp = 'Отвечай кратко и по делу. Без размышлений вслух. Сразу ответ.'
    return clean_thinking(model.chat(messages=[{'role': 'user', 'content': text}], system_prompt=sp, temperature=0.7))

def on_translate(text, src_lang, tgt_lang):
    lang_map = {
        'Русский': 'Russian', 'Английский': 'English', 'Немецкий': 'German',
        'Французский': 'French', 'Испанский': 'Spanish', 'Китайский': 'Chinese'
    }
    src = lang_map.get(src_lang, src_lang)
    tgt = lang_map.get(tgt_lang, tgt_lang)
    
    if src == 'German':
        prompt = f'Übersetze den folgenden Text ins Russische:\n\n{text}'
    else:
        prompt = f'Translate from {src} to {tgt}:\n\n{text}'
    
    return translator_model.chat(messages=[{'role': 'user', 'content': prompt}], temperature=0.1, max_tokens=1000, top_p=0.9)

def on_enhance_photo(path):
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    img = Image.open(path).convert('RGB')
    w, h = img.size
    img = img.resize((w * 3, h * 3), Image.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=2)
    img = img.filter(ImageFilter.MedianFilter(size=3))
    img = img.filter(ImageFilter.SMOOTH_MORE)
    img = ImageEnhance.Sharpness(img).enhance(2.5)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
    img = ImageEnhance.Color(img).enhance(1.4)
    img = ImageEnhance.Contrast(img).enhance(1.5)
    img = ImageEnhance.Brightness(img).enhance(1.15)
    img = img.filter(ImageFilter.SMOOTH)
    result_path = path.rsplit('.', 1)[0] + '_enhanced.jpg'
    img.save(result_path, quality=98)
    return result_path

def on_chef(query):
    sp = 'Ты — шеф-повар. Отвечай кратко и по делу.'
    prompt = f'База рецептов:\n{recipes_db[:2000]}\n\nВопрос: {query}'
    return clean_thinking(model.chat(messages=[{'role': 'user', 'content': prompt}], system_prompt=sp, temperature=0.5, max_tokens=600))

def on_tutor(query, age, action):
    sp = 'Ты — репетитор. Отвечай кратко.'
    prompt = f'База знаний:\n{study_db[:2000]}\n\nДействие: {action}\nВопрос: {query}'
    return clean_thinking(model.chat(messages=[{'role': 'user', 'content': prompt}], system_prompt=sp, temperature=0.5, max_tokens=600))

def on_therapist(query, age, temp):
    sp = 'Ты — врач-терапевт. Отвечай кратко.'
    context = f'База знаний:\n{medical_db[:2000]}\n\nПациент: {query}'
    if age: context += f'\nВозраст: {age}'
    if temp: context += f'\nТемпература: {temp}'
    return clean_thinking(model.chat(messages=[{'role': 'user', 'content': context}], system_prompt=sp, temperature=0.3, max_tokens=600))

def on_psychologist(msg, context):
    sp = 'Ты — психотерапевт. Отвечай КОРОТКО (1-3 предложения).'
    prompt = f'База знаний:\n{therapy_db[:1500]}\n\nИстория:\n{context}\n\nКлиент: {msg}\n\nОтвет:'
    return clean_thinking(model.chat(messages=[{'role': 'user', 'content': prompt}], system_prompt=sp, temperature=0.9, max_tokens=200))

def on_ocr_image(image_path):
    """Распознавание текста через GLM-OCR (Ollama API)"""
    import ollama
    
    try:
        response = ollama.chat(
            model='glm-ocr',
            messages=[{
                'role': 'user',
                'content': 'Extract all text from this image. Return only the text.',
                'images': [image_path]
            }]
        )
        return response['message']['content'].strip()
    except Exception as e:
        return f"[OCR error: {e}]"

def on_vision_analyze(image_base64, prompt):
    """Анализ изображений отключён"""
    return "[Анализ изображений отключён. Используйте вкладку 'Книги' для OCR.]"

gui.send_callback = on_chat
gui.translate_callback = on_translate
gui.photo_callback = on_enhance_photo
gui.chef_callback = on_chef
gui.tutor_callback = on_tutor
gui.therapist_callback = on_therapist
gui.psychologist_callback = on_psychologist
gui.ocr_callback = on_ocr_image
gui.vision_chat_callback = on_vision_analyze

gui.set_status('Готов')
print('Интерфейс готов')
root.mainloop()