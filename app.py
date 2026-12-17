import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from search import Searcher

app = FastAPI()
S = Searcher()
if not Path("results/threshold.json").exists():
    raise SystemExit("Run evaluate.py first to set the abstain threshold.")
T = json.loads(Path("results/threshold.json").read_text())["threshold"]

class Q(BaseModel):
    text: str = Field(min_length=5, max_length=50000)
    lang: str = Field("", max_length=8)

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/search")
def search(q: Q):
    if len(q.text.split()) > 5000:
        raise HTTPException(422, "Limit is 5000 words")
    hits = S.search(q.text.strip(), 5, cache=False)

    print("TOP RESULTS:", [
        (h["lang"], round(h["score"], 3), h["claim"][:100])
        for h in hits
    ])

    if not hits or hits[0]["score"] < T:
        return {"matches": []}
    out = []
    for h in hits:
        if h["score"] >= T:
            also = S.also_seen(h)
            local = h if h["lang"] == q.lang else next((d for d in also if d["lang"] == q.lang), None)
            out.append({**h, "also": also, "local": local})
    return {"matches": out}
