"""queries.csv columns: query,lang,expected_ids,tag  (empty expected_ids = should abstain)"""
import csv, hashlib, json, re
from pathlib import Path
import numpy as np
from rank_bm25 import BM25Okapi
from search import Searcher

def tok(s):
    return re.findall(r"""[^\s.,!?;:'"()\[\]।|\-]+""", s.lower())

S = Searcher()
bm25 = BM25Okapi([tok(d["claim"]) for d in S.docs])
lang_of = {d["id"]: d["lang"] for d in S.docs}
rows = list(csv.DictReader(open("queries.csv", encoding="utf-8-sig")))
for r in rows:
    r["gold"] = {x for x in r["expected_ids"].split("|") if x}
    if r["gold"] - set(lang_of):
        raise SystemExit(f"Unknown id in: {r['query'][:60]}")
    hits = S.search(r["query"])
    r["top"] = hits[0]["score"]
    r["hit"] = any(h["id"] in r["gold"] for h in hits)
    best = np.argsort(bm25.get_scores(tok(r["query"])))[::-1][:10]
    r["bm"] = any(S.docs[i]["id"] in r["gold"] for i in best)
    r["dev"] = int(hashlib.md5(r["query"].encode()).hexdigest(), 16) % 2 == 0

def balanced(t, data):
    parts = [[r["top"] >= t for r in data if r["gold"]],
             [r["top"] < t for r in data if not r["gold"]]]
    parts = [np.mean(p) for p in parts if p]
    return float(np.mean(parts))

dev = [r for r in rows if r["dev"]]
test = [r for r in rows if not r["dev"]]
if not any(r["gold"] for r in dev) or all(r["gold"] for r in dev):
    raise SystemExit("Add more queries: need both matching and unrelated ones.")
t = float(max(sorted({r["top"] for r in dev}), key=lambda x: balanced(x, dev)))

out = ["| Slice | n | Param 2 success@10 | BM25 success@10 |", "|---|---|---|---|"]
pos = [r for r in rows if r["gold"]]
def add(name, data):
    if data:
        out.append(f"| {name} | {len(data)} | {np.mean([r['hit'] for r in data]):.2f} "
                   f"| {np.mean([r['bm'] for r in data]):.2f} |")
add("Overall", pos)
add("Same-language", [r for r in pos if r["lang"] in {lang_of[i] for i in r["gold"]}])
add("Cross-language", [r for r in pos if r["lang"] not in {lang_of[i] for i in r["gold"]}])
for l in sorted({r["lang"] for r in pos}):
    add("Language: " + l, [r for r in pos if r["lang"] == l])
for g in sorted({r["tag"] for r in pos if r["tag"]}):
    add("Tag: " + g, [r for r in pos if r["tag"] == g])
out += ["", f"Abstain threshold (chosen on {len(dev)} dev queries): {t:.3f}. "
            f"Balanced answer/abstain accuracy on {len(test)} held-out queries: {balanced(t, test):.2f}.",
        "", "Failures:"]
for r in rows:
    if (r["gold"] and (not r["hit"] or r["top"] < t)) or (not r["gold"] and r["top"] >= t):
        out.append(f"- [{r['lang']} {r['tag']}] {r['query'][:100]} (top score {r['top']:.3f})")
Path("results").mkdir(exist_ok=True)
Path("results/results.md").write_text("\n".join(out), encoding="utf-8")
Path("results/threshold.json").write_text(json.dumps({"threshold": t}))
print("\n".join(out))
