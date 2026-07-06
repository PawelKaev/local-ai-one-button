import chromadb

class VectorStore:
    def __init__(self, collection_name: str = "my_documents", persist_path: str = "./chroma_data"):
        self._client = chromadb.PersistentClient(path=persist_path)
        self._collection = self._client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, ids, embeddings, documents, metadatas=None):
        self._collection.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def search(self, query_embedding, n_results=5):
        return self._collection.query(query_embeddings=[query_embedding], n_results=n_results)

    def count(self):
        return self._collection.count()

    def clear(self):
        name = self._collection.name
        self._client.delete_collection(name)
        self._collection = self._client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"}
        )
