from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
import os

sys.path.append('..')
from first import SimpleRAG

app = FastAPI()

# 允许所有来源的CORS（仅用于演示）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

rag = SimpleRAG()

class Question(BaseModel):
    question: str
    k: int = 5
    temperature: float = 0.1

@app.get("/")
def root():
    return {"message": "RAG API 正在运行"}

@app.post("/ask")
def ask_question(q: Question):
    """回答问题"""
    try:
        answer = rag.ask(
            question=q.question,
            k=q.k,
            temperature=q.temperature
        )
        return {"answer": answer}
    except Exception as e:
        return {"error": str(e), "answer": "处理问题时出错"}
# 初始化后运行uvicorn api:app --reload --port 8000