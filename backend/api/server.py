from fastapi import FastAPI
from pydantic import BaseModel
import os
from fastapi.middleware.cors import CORSMiddleware

from backend.core.repo_manager import clone_repo
from backend.core.code_parser import CodeParser
from backend.core.embedder import CodeEmbedder
from backend.core.vector_db import VectorDatabase
from backend.core.rag_engine import RAGEngine


app = FastAPI(

    title="Tabby AI Backend",
    description="AI powered code understanding system",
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

    repo_url:str


class QuestionRequest(BaseModel):

    question:str


# Initialize once (important)
embedder = CodeEmbedder()

vector_db = VectorDatabase()

rag_engine = RAGEngine(

    embedder,
    vector_db

)


@app.get("/")
def root():

    return {

        "message":"Tabby AI backend running"

    }


@app.post("/index_repo")
def index_repository(request:RepoRequest):

    print("Cloning repository...")

    repo_path = clone_repo(request.repo_url)

    print("Parsing repository...")

    parser = CodeParser(repo_path)
    documents = parser.build_documents()
    if len(documents) == 0:
        return {

        "status":"no valid code files found",

        "files_indexed":0

    }

    print(f"{len(documents)} files found")

    print("Generating embeddings...")

    embeddings = embedder.generate_embeddings(
        documents
    )

    print("Storing embeddings...")

    vector_db.store_embeddings(

        documents,
        embeddings

    )

    return {

        "status":"repository indexed",

        "files_indexed":len(documents)

    }


@app.get("/files")
def get_files():

    files=[]

    for root,_,filenames in os.walk("repos"):

        for f in filenames:

            files.append(

                os.path.join(root,f)

            )

    return {

        "files":files

    }


@app.get("/file")
def get_file_content(path:str):

    try:

        with open(

            path,
            "r",
            encoding="utf-8",
            errors="ignore"

        ) as f:

            content=f.read()

        return {

            "content":content

        }

    except:

        return {

            "content":"error reading file"

        }


@app.post("/ask")
def ask_question(request:QuestionRequest):

    result = rag_engine.answer_question(

        request.question

    )

    return {

        "response":result

    }