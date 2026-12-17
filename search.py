"""python search.py build  |  python search.py find WORD"""
import json, sys
from pathlib import Path
import faiss
from embed import embed

DUP = 0.90  # similarity for "also seen in"; check a few pairs by eye

def load_corpus():
    with open("data/corpus.jsonl", encoding="utf-8") as f:
        return [json.loads(x) for x in f]

class Searcher:
    def __init__(self):
        self.index = faiss.read_index("index/claims.faiss")
        self.docs = json.loads(Path("index/docs.json").read_text(encoding="utf-8"))

    def search(self, text, k=10, cache=True):
        w = text.split()  # long input: embed overlapping 200-word parts, keep the best score
        parts = [" ".join(w[i:i + 200]) for i in range(0, max(len(w) - 40, 1), 160)]
        scores, ids = self.index.search(embed(parts, "query", cache), k)
        best = {}
        for s, i in zip(scores.ravel(), ids.ravel()):
            if i >= 0:
                best[int(i)] = max(float(s), best.get(int(i), -1.0))
        top = sorted(best, key=best.get, reverse=True)[:k]
        return [{**self.docs[i], "score": best[i], "pos": i} for i in top]

    def also_seen(self, doc):
        v = self.index.reconstruct(doc["pos"]).reshape(1, -1)
        scores, ids = self.index.search(v, 20)
        return [self.docs[i] for s, i in zip(scores[0], ids[0])
                if i >= 0 and s >= DUP and self.docs[i]["lang"] != doc["lang"]]

if __name__ == "__main__":
    if sys.argv[1] == "find":
        for d in load_corpus():
            if sys.argv[2].lower() in d["claim"].lower():
                print(d["id"], d["lang"], d["claim"][:150])
    else:
        docs = load_corpus()
        vecs = embed([d["claim"] for d in docs], "document")
        index = faiss.IndexFlatIP(vecs.shape[1])
        index.add(vecs)
        Path("index").mkdir(exist_ok=True)
        faiss.write_index(index, "index/claims.faiss")
        Path("index/docs.json").write_text(json.dumps(docs, ensure_ascii=False), encoding="utf-8")
        print("Indexed", len(docs))
