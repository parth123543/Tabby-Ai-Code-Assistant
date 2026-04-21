from typing import List, Dict
from sentence_transformers import SentenceTransformer
import numpy as np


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

            content = doc.get("content", "")

            if content.strip():
                texts.append(
    f"File: {doc.get('file_path','')}\n"
    f"Language: {doc.get('language','')}\n"
    f"Code:\n{content}"
)

        return texts

    def generate_embeddings(self, documents: List[Dict]) -> np.ndarray:
        """
        Generate embeddings for document chunks.
        """

        texts = self.extract_texts(documents)

        if not texts:
            return np.array([])

        print(f"Generating embeddings for {len(texts)} chunks")

        embeddings = self.model.encode(

            texts,
            batch_size=8,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True   # IMPORTANT improvement

        )

        return embeddings

    def encode_query(self, query: str) -> List[float]:
        """
        Convert user query into embedding vector.
        """

        embedding = self.model.encode(

            query,
            convert_to_numpy=True,
            normalize_embeddings=True   # IMPORTANT

        )

        return embedding.tolist()