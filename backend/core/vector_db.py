import os
import uuid
import logging
from typing import List, Dict, Any

from chromadb import Client
from chromadb.config import Settings


# =========================================================
# LOGGER SETUP
# =========================================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VectorDB")


# =========================================================
# VECTOR DATABASE CLASS
# =========================================================

class VectorDatabase:
    """
    Production-grade Vector Database wrapper using ChromaDB.
    Handles:
    - Storage
    - Retrieval
    - File tracking
    - Collection lifecycle
    """

    def __init__(self, persist_dir: str = "chroma_db"):

        self.persist_dir = persist_dir

        # Ensure directory exists
        os.makedirs(self.persist_dir, exist_ok=True)

        logger.info("Initializing ChromaDB...")

        self.client = Client(
            Settings(
                persist_directory=self.persist_dir,
                anonymized_telemetry=False
            )
        )

        self.collection_name = "repo"

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

        self.file_registry = set()

        logger.info("Vector DB ready")

    # =====================================================
    # RESET COLLECTION
    # =====================================================

    def reset_collection(self):

        logger.warning("Resetting collection...")

        try:
            self.client.delete_collection(self.collection_name)
        except Exception as e:
            logger.warning(f"Delete failed (safe): {e}")

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

        self.file_registry = set()

    # =====================================================
    # STORE EMBEDDINGS
    # =====================================================

    def store_embeddings(
        self,
        documents: List[Dict],
        embeddings: List[List[float]]
    ):

        if not documents or len(embeddings) == 0:
            logger.warning("No embeddings to store")
            return

        logger.info(f"Storing {len(documents)} documents...")

        self.reset_collection()

        ids = []
        texts = []
        metas = []
        vectors = []

        for i, doc in enumerate(documents):

            doc_id = str(uuid.uuid4())

            ids.append(doc_id)

            texts.append(doc.get("content", ""))

            metas.append({
                "file": doc.get("file_path", ""),
                "index": i
            })

            vectors.append(embeddings[i])

            self.file_registry.add(doc.get("file_path", ""))

        self.collection.add(
            ids=ids,
            documents=texts,
            metadatas=metas,
            embeddings=vectors
        )

        logger.info("Embeddings stored successfully")

    # =====================================================
    # SEARCH
    # =====================================================

    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5
    ) -> Dict[str, Any]:

        if not query_embedding:
            logger.warning("Empty query embedding")
            return {}

        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )

            logger.info(f"Retrieved {n_results} results")

            return results

        except Exception as e:
            logger.error(f"Search error: {e}")
            return {}

    # =====================================================
    # FILTERED SEARCH
    # =====================================================

    def search_with_filter(
        self,
        query_embedding: List[float],
        file_extensions: List[str],
        n_results: int = 5
    ):

        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results * 2
            )

            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]

            filtered_docs = []
            filtered_meta = []

            for d, m in zip(docs, metas):

                file_path = m.get("file", "")

                if any(file_path.endswith(ext) for ext in file_extensions):
                    filtered_docs.append(d)
                    filtered_meta.append(m)

            return {
                "documents": [filtered_docs[:n_results]],
                "metadatas": [filtered_meta[:n_results]]
            }

        except Exception as e:
            logger.error(f"Filtered search error: {e}")
            return {}

    # =====================================================
    # GET ALL FILES
    # =====================================================

    def get_all_files(self) -> List[str]:
        return sorted(list(self.file_registry))

    # =====================================================
    # GET STATS
    # =====================================================

    def stats(self):

        try:
            count = self.collection.count()

            return {
                "total_vectors": count,
                "total_files": len(self.file_registry)
            }

        except Exception as e:
            logger.error(f"Stats error: {e}")
            return {}

    # =====================================================
    # DELETE FILE DATA
    # =====================================================

    def delete_file(self, file_path: str):

        logger.info(f"Deleting file from DB: {file_path}")

        try:
            results = self.collection.get()

            ids = results.get("ids", [])
            metas = results.get("metadatas", [])

            delete_ids = []

            for i, meta in enumerate(metas):
                if meta.get("file") == file_path:
                    delete_ids.append(ids[i])

            if delete_ids:
                self.collection.delete(ids=delete_ids)

            if file_path in self.file_registry:
                self.file_registry.remove(file_path)

        except Exception as e:
            logger.error(f"Delete error: {e}")

    # =====================================================
    # CLEAR DATABASE
    # =====================================================

    def clear_all(self):
        logger.warning("Clearing entire vector DB")
        self.reset_collection()

    # =====================================================
    # HEALTH CHECK
    # =====================================================

    def health_check(self):

        try:
            self.collection.count()
            return True
        except:
            return False