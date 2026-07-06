from embedder import Embedder
from vector_store import VectorStore

print("Загрузка embedding-модели...")
emb = Embedder()
store = VectorStore()

# Добавим пару тестовых документов
texts = [
    "Гарантийный срок на оборудование — 12 месяцев.",
    "Стороны обязаны уведомлять друг друга об изменении реквизитов.",
    "В случае просрочки оплаты начисляется пеня 0.1% за день.",
    "Поставщик гарантирует устранение недостатков в течение 30 дней."
]

embeddings = emb.embed_documents(texts)
store.add_documents(
    ids=[f"doc_{i}" for i in range(len(texts))],
    embeddings=embeddings,
    documents=texts,
    metadatas=[{"source": "test.txt"} for _ in texts]
)

# Задаём вопрос и ищем
query = "Какие гарантийные обязательства у поставщика?"
query_vec = emb.embed_query(query)
results = store.search(query_vec, n_results=2)

print(f"\nВопрос: {query}")
print("Найденные фрагменты:")
for doc in results["documents"][0]:
    print(f"  • {doc}")
