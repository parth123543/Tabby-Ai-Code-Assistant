import ollama
import traceback
import re
from typing import List, Dict, Tuple, Any


class RAGEngine:
    """
    Production-grade RAG Engine for codebase understanding.
    """

    # =========================================================
    # INIT
    # =========================================================
    def __init__(self, embedder, vector_db, summary=None):

        self.embedder = embedder
        self.vector_db = vector_db
        self.summary = summary or {}

        # Retrieval tuning
        self.max_candidates = 30
        self.max_final_chunks = 12

        # Context control
        self.max_context_chars = 20000

        # Keyword weights
        self.keyword_weight = 2.5
        self.semantic_weight = 1.0

    # =========================================================
    # QUERY CLASSIFICATION
    # =========================================================
    def classify_query(self, query: str) -> str:

        q = query.lower()

        if any(x in q for x in ["background", "color", "css", "style"]):
            return "ui"

        if any(x in q for x in ["api", "backend", "route", "server"]):
            return "backend"

        if any(x in q for x in ["what is this", "about", "project"]):
            return "summary"

        if any(x in q for x in ["bug", "error", "fix"]):
            return "debug"

        return "general"

    # =========================================================
    # FILE FILTER
    # =========================================================
    def file_filter(self, qtype: str):

        mapping = {
            "ui": [".css", ".scss", ".html", ".tsx", ".jsx"],
            "backend": [".py", ".js", ".ts"],
            "summary": None,
            "debug": None,
            "general": None
        }

        return mapping.get(qtype)

    # =========================================================
    # TOKENIZER
    # =========================================================
    def tokenize(self, text: str) -> List[str]:
        return re.findall(r"\w+", text.lower())

    # =========================================================
    # KEYWORD SCORING
    # =========================================================
    def keyword_score(self, doc: str, query_tokens: List[str]) -> float:

        doc_lower = doc.lower()
        score = 0

        for token in query_tokens:
            if token in doc_lower:
                score += 1

        return score

    # =========================================================
    # SEMANTIC RETRIEVAL (IMPROVED)
    # =========================================================
    def semantic_retrieval(self, query: str):

        embedding = self.embedder.encode_query(query)

        results = self.vector_db.search(
            embedding,
            n_results=self.max_candidates
        )

        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]

        # 🔥 PRIORITY BOOST
        priority_docs = []
        priority_metas = []

        for d, m in zip(docs, metas):
            path = m.get("file", "").lower()

            if any(x in path for x in [
                "readme", "app", "main", "index", "home"
            ]):
                priority_docs.append(d)
                priority_metas.append(m)

        docs = priority_docs + docs
        metas = priority_metas + metas

        return docs, metas

    # =========================================================
    # FILTER BY FILE TYPE
    # =========================================================
    def apply_file_filter(self, docs, metas, extensions):

        if not extensions:
            return docs, metas

        f_docs = []
        f_metas = []

        for d, m in zip(docs, metas):
            path = m.get("file", "")

            if any(path.endswith(ext) for ext in extensions):
                f_docs.append(d)
                f_metas.append(m)

        return f_docs, f_metas

    # =========================================================
    # HYBRID RANKING
    # =========================================================
    def hybrid_rank(self, docs, metas, query: str):

        query_tokens = self.tokenize(query)

        scored = []

        for doc, meta in zip(docs, metas):

            k_score = self.keyword_score(doc, query_tokens)

            final_score = (
                k_score * self.keyword_weight +
                self.semantic_weight
            )

            scored.append((final_score, doc, meta))

        scored.sort(reverse=True, key=lambda x: x[0])

        final_docs = [x[1] for x in scored[:self.max_final_chunks]]
        final_metas = [x[2] for x in scored[:self.max_final_chunks]]

        return final_docs, final_metas

    # =========================================================
    # CONTEXT BUILDER (IMPROVED)
    # =========================================================
    def build_context(self, docs, metas):

        context_blocks = []
        total_chars = 0

        for doc, meta in zip(docs, metas):

            snippet = "\n".join(doc.split("\n")[:25])

            block = f"""
FILE: {meta.get("file")}

CODE:
{snippet}

-------------------------
"""

            total_chars += len(block)

            if total_chars > self.max_context_chars:
                break

            context_blocks.append(block)

        return "\n".join(context_blocks)

    # =========================================================
    # PROMPT BUILDER (FIXED)
    # =========================================================
    def build_prompt(self, query: str, context: str, qtype: str):

        return f"""
You are a senior software engineer analyzing a GitHub repository.

========================================
IMPORTANT RULES
========================================

- Use the provided code as primary source
- You ARE allowed to infer based on patterns
- Do NOT refuse simple questions
- Be confident and helpful
- NEVER say "I don't know" unless absolutely impossible

========================================
PROJECT SUMMARY
========================================
{self.summary}

========================================
ANALYSIS STRATEGY
========================================

- Identify project type
- Look at structure and components
- Connect files logically
- Explain clearly

========================================
OUTPUT FORMAT
========================================

ANSWER:

FILE:

CODE:

EXPLANATION:

FINAL SUMMARY:

========================================
CONTEXT:
{context}

========================================
QUESTION:
{query}

"""

    # =========================================================
    # MAIN PIPELINE
    # =========================================================
    def answer_question(self, query: str):

        try:
            # Step 1: classify
            qtype = self.classify_query(query)

            # Step 2: retrieval
            docs, metas = self.semantic_retrieval(query)

            if not docs:
                return {"answer": "No relevant code found"}

            # 🔥 FALLBACK BOOST
            if len(docs) < 3:
                docs, metas = self.semantic_retrieval(
                    "project overview structure main files"
                )

            # Step 3: filter
            extensions = self.file_filter(qtype)
            docs, metas = self.apply_file_filter(docs, metas, extensions)

            # Step 4: ranking
            docs, metas = self.hybrid_rank(docs, metas, query)

            # Step 5: context
            context = self.build_context(docs, metas)

            # Step 6: prompt
            prompt = self.build_prompt(query, context, qtype)

            # Step 7: LLM
            stream = ollama.chat(
                model="qwen2.5:3b",
                messages=[{"role": "user", "content": prompt}],
                stream=True,
                options={
                    "temperature": 0.15,
                    "num_predict": 1000
                }
            )

            answer = ""

            for chunk in stream:
                if "message" in chunk:
                    answer += chunk["message"]["content"]

            return {
                "answer": answer,
                "chunks_used": len(docs)
            }

        except Exception as e:
            traceback.print_exc()
            return {"answer": f"Error: {str(e)}"}