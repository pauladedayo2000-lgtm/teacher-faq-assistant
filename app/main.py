"""FastAPI app: search endpoint, unresolved-question log, and web page."""
import json
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.retriever import Retriever

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "logs" / "unresolved.jsonl"
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Teacher FAQ Retrieval Assistant")
retriever = Retriever()


class Question(BaseModel):
    question: str


class Flag(BaseModel):
    question: str
    note: str = ""


def log_entry(question, best_score, reason, note=""):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "question": question,
        "best_score": best_score,
        "reason": reason,
        "note": note,
    }
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


@app.post("/search")
def search(body: Question):
    result = retriever.search(body.question)
    if not result["answer_found"] and result["reason"] in ("below_threshold", "weak_match"):
        log_entry(result["question"], result["best_score"], result["reason"])
    return result


@app.post("/flag")
def flag(body: Flag):
    log_entry(body.question.strip()[:500], None, "user_flagged", body.note[:200])
    return {"status": "logged"}


@app.get("/unresolved")
def unresolved():
    if not LOG_FILE.exists():
        return {"count": 0, "items": []}
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    items = [json.loads(line) for line in lines if line.strip()]
    return {"count": len(items), "items": items}


@app.get("/health")
def health():
    return {"status": "ok", "passages": len(retriever.passages)}


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")