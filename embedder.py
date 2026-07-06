from sentence_transformers import SentenceTransformer

class Embedder:
    def __init__(self, model_name: str = "intfloat/multilingual-e5-base", device: str = "cpu"):
        self.model = SentenceTransformer(model_name, device=device)

    def embed_query(self, text: str) -> list:
        return self.model.encode([f"query: {text}"])[0].tolist()

    def embed_documents(self, texts: list) -> list:
        return self.model.encode([f"passage: {t}" for t in texts]).tolist()
