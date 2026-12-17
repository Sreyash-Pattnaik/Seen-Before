"""The ONLY model access in the project: BharatGen Param 2 Embedding."""
import hashlib, json, os, sqlite3, time
from pathlib import Path
import numpy as np
import requests
from dotenv import load_dotenv

load_dotenv()
BATCH = 16  # adjust to the documented limit

class Retryable(Exception):
    pass

def request_embeddings(texts, kind):
    """POST to BharatGen's embeddings endpoint. The same request serves queries and documents."""
    r = requests.post("https://api-3cf4b59f.bharatgen.com/v1/embeddings",
                      headers={"Authorization": "Bearer " + os.environ["PARAM2_API_KEY"]},
                      json={"model": "param2-embedding", "input": texts}, timeout=60)
    if r.status_code == 429 or r.status_code >= 500:
        raise Retryable(r.status_code)
    if not r.ok:
        raise RuntimeError(f"Param 2 error {r.status_code}: {r.text[:300]}")
    data = sorted(r.json()["data"], key=lambda d: d.get("index", 0))
    return [d["embedding"] for d in data]

def embed(texts, kind, cache=True):
    Path("cache").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    db = sqlite3.connect("cache/emb.db")
    db.execute("CREATE TABLE IF NOT EXISTS e(k TEXT PRIMARY KEY, v BLOB)")
    keys = [hashlib.sha256(f"{kind}\0{t}".encode()).hexdigest() for t in texts]
    found = {}
    if cache:
        for k in keys:
            row = db.execute("SELECT v FROM e WHERE k=?", (k,)).fetchone()
            if row:
                found[k] = np.frombuffer(row[0], dtype="float32")
    todo = list({k: t for k, t in zip(keys, texts) if k not in found}.items())
    for s in range(0, len(todo), BATCH):
        part = todo[s:s + BATCH]
        for attempt in range(8):
            status = "ok"
            try:
                vecs = request_embeddings([t for _, t in part], kind)
            except (Retryable, requests.ConnectionError, requests.Timeout) as e:
                status = type(e).__name__
                if attempt == 7:
                    raise
            finally:
                with open("logs/calls.jsonl", "a") as f:  # no text or key logged
                    f.write(json.dumps({"time": time.time(), "model": "Param 2 Embedding",
                        "kind": kind, "texts": len(part), "status": status}) + "\n")
            if status == "ok":
                break
            time.sleep(min(60, 2 ** attempt))
        if len(vecs) != len(part):
            raise ValueError("Vector count does not match text count")
        for (k, _), v in zip(part, vecs):
            v = np.asarray(v, dtype="float32")
            v /= np.linalg.norm(v)
            found[k] = v
            if cache:
                db.execute("INSERT OR REPLACE INTO e VALUES(?,?)", (k, v.tobytes()))
        db.commit()
        if len(todo) > BATCH:
            print(f"{s + len(part)}/{len(todo)} embedded", flush=True)
    db.close()
    return np.stack([found[k] for k in keys])
