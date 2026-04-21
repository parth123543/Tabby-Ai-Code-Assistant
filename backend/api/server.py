from fastapi import FastAPI
from pydantic import BaseModel
import os
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from core.repo_manager import clone_repo
from core.code_parser import CodeParser
from core.embedder import CodeEmbedder
from core.vector_db import VectorDatabase
from core.rag_engine import RAGEngine
from core.repo_analyzer import RepoAnalyzer

print("SERVER FILE LOADED ✅")

app = FastAPI(
    title="Tabby AI Backend",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RepoRequest(BaseModel):
    repo_url: str


class QuestionRequest(BaseModel):
    question: str


# 🔥 FIXED BASE PATH (IMPORTANT)
BASE_REPO_PATH = str(
    Path(__file__).resolve().parent.parent.parent / "repos"
)

print("REPO PATH:", BASE_REPO_PATH)


indexing_status = {
    "status": "idle",
    "progress": 0,
    "step": ""
}


embedder = CodeEmbedder()
vector_db = VectorDatabase()
rag_engine = RAGEngine(embedder, vector_db, {})


@app.get("/")
def root(): 
    return {"message": "Tabby backend running"}


@app.get("/index_status")
def index_status_api():
    return indexing_status


@app.post("/index_repo")
def index_repository(request: RepoRequest):

    try:
        indexing_status["status"] = "running"
        indexing_status["progress"] = 10
        indexing_status["step"] = "Cloning repo"

        repo_path = clone_repo(request.repo_url)

        indexing_status["progress"] = 30
        indexing_status["step"] = "Parsing files"

        parser = CodeParser(repo_path)
        documents = parser.build_documents()

        if not documents:
            indexing_status["status"] = "failed"
            return {"status": "no files"}

        indexing_status["progress"] = 60
        indexing_status["step"] = "Embedding"

        embeddings = embedder.generate_embeddings(documents)

        indexing_status["progress"] = 80
        indexing_status["step"] = "Storing"

        vector_db.store_embeddings(documents, embeddings)

        analyzer = RepoAnalyzer(documents)
        summary = analyzer.summary()

        indexing_status["status"] = "done"
        indexing_status["progress"] = 100
        indexing_status["step"] = "Done"

        return {
            "status": "ok",
            "files_indexed": len(documents),
            "summary": summary
        }

    except Exception as e:
        indexing_status["status"] = "failed"
        indexing_status["step"] = str(e)
        return {"error": str(e)}


# ✅ FILE LIST (FIXED)
@app.get("/files")
def get_files():

    files = []

    for root, _, filenames in os.walk(BASE_REPO_PATH):
        for f in filenames:

            full_path = os.path.join(root, f)

            relative = os.path.relpath(full_path, BASE_REPO_PATH)
            relative = relative.replace("\\", "/")

            # remove repo folder
            parts = relative.split("/")
            if len(parts) > 1:
                relative = "/".join(parts[1:])

            files.append(relative)

    print("FILES:", len(files))

    return {"files": files}


# ✅ FILE CONTENT (FIXED)
@app.get("/file")
def get_file(path: str):

    for root, _, files in os.walk(BASE_REPO_PATH):

        for f in files:

            full_path = os.path.join(root, f)

            relative = os.path.relpath(full_path, BASE_REPO_PATH)
            relative = relative.replace("\\", "/")

            if relative.endswith(path):

                with open(full_path, "r", encoding="utf-8", errors="ignore") as file:
                    return {"content": file.read()}

    return {"content": "File not found"}


@app.post("/ask")
def ask(request: QuestionRequest):

    result = rag_engine.answer_question(request.question)

    return {"response": result}