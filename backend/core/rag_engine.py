from backend.core.embedder import CodeEmbedder
from backend.core.vector_db import VectorDatabase
import ollama


class RAGEngine:

    def __init__(self, embedder, vector_db):

        self.embedder = embedder

        self.vector_db = vector_db


    def retrieve_relevant_code(self, query:str, top_k:int=5):

        try:

            query_embedding = self.embedder.model.encode(

                query

            ).tolist()

            results = self.vector_db.search(

                query_embedding,
                top_k

            )

            return results

        except Exception as e:

            print("retrieval error",e)

            return None


    def format_context(self,results):

        if results is None:

            return ""

        if "documents" not in results:

            return ""

        documents = results["documents"][0]

        metadatas = results["metadatas"][0]

        context=[]

        for doc,meta in zip(documents,metadatas):

            file_path = meta.get(

                "file_path",
                "unknown"

            )

            context.append(

f"""
FILE: {file_path}

{doc}

----------------
"""
            )

        return "\n".join(context)


    def answer_question(self,query:str):

        results = self.retrieve_relevant_code(

            query

        )

        context = self.format_context(

            results

        )

        if context=="":

            return {

                "answer":"No relevant code found"

            }

        prompt=f"""

You are a senior software engineer analyzing a repository.

Answer clearly.

Always include:

ANSWER:
RELEVANT FILES:
SUGGESTED CHANGES:

CODE:

{context}

QUESTION:

{query}

"""

        try:

            response = ollama.chat(

                model="codellama:7b",

                messages=[

                    {

                        "role":"user",

                        "content":prompt

                    }

                ]

            )

            return {

                "answer":

                response['message']['content']

            }

        except Exception as e:

            print(e)

            return {

                "answer":"LLM error"

            }