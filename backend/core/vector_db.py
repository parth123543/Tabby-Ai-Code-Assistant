import chromadb
from typing import List, Dict


class VectorDatabase:
    """
    Handles storage and retrieval of embeddings using ChromaDB.
    """

    def __init__(self, collection_name: str = "codebase"):

        print("Initializing vector database...")

        self.client = chromadb.Client()

        self.collection = self.client.get_or_create_collection(
            name=collection_name
        )

        print("Vector database ready.")

    def store_embeddings(self, documents: List[Dict], embeddings):

        print("Storing embeddings in database...")

        ids = []
        texts = []
        metadatas = []

        for i, doc in enumerate(documents):

            ids.append(str(i))

            texts.append(doc["content"])

            metadatas.append(
                {
                    "file_path": doc["file_path"],
                    "language": doc["language"]
                }
            )

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(f"{len(ids)} code documents stored.")

    def search(self, query_embedding, n_results: int = 5):

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )

        return results