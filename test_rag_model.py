from local_model import LocalModel
from embedder import Embedder
from vector_store import VectorStore

print('Загрузка моделей...')
model = LocalModel(
    model_path='models/meta-llama-3.1-8b-instruct-hf-q4_k_m.gguf',
    n_ctx=2048, n_threads=8, n_gpu_layers=-1
)
emb = Embedder()
store = VectorStore()

texts = [
    'Гарантийный срок на оборудование — 12 месяцев.',
    'Стороны обязаны уведомлять друг друга об изменении реквизитов.',
    'В случае просрочки оплаты начисляется пеня 0.1% за день.',
    'Поставщик гарантирует устранение недостатков в течение 30 дней.'
]
embeddings = emb.embed_documents(texts)
store.add_documents(
    ids=[f'doc_{i}' for i in range(len(texts))],
    embeddings=embeddings,
    documents=texts,
    metadatas=[{'file_name': 'contract.txt'} for _ in texts]
)

question = 'Какие гарантийные обязательства у поставщика?'
print(f'\nВопрос: {question}')
answer = model.ask_documents(question, store, emb)
print(f'Ответ: {answer}')
