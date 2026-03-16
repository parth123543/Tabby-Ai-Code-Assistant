from typing import List, Dict
from sentence_transformers import SentenceTransformer


class CodeEmbedder:
    """
    Responsible for converting code documents into vector embeddings.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):

        print("Loading embedding model...")

        self.model = SentenceTransformer(model_name)

        print("Embedding model loaded.")

    def extract_texts(self, documents: List[Dict]) -> List[str]:
        """
        Extract only the code content from documents.
        """

        texts = []

        for doc in documents:
            texts.append(doc["content"])

        return texts

    def generate_embeddings(self, documents):
        texts = self.extract_texts(documents)
        print(f"Generating embeddings for {len(texts)} files")
        embeddings = self.model.encode(
             texts,
             batch_size=8,   # IMPORTANT
             show_progress_bar=True,
             convert_to_numpy=True
             )
        return embeddings
    def encode_query(self, query):
        return self.model.encode(query).tolist()