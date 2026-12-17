"""Build the corpus from Google Fact Check Tools API (data only, no verdicts stored)."""
import json, os, time, hashlib
from collections import Counter
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.environ["FACTCHECK_API_KEY"]
URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
SITES = ["boomlive.in", "hindi.boomlive.in", "bangla.boomlive.in", "altnews.in", "factly.in",
         "newschecker.in", "vishvasnews.com", "thequint.com", "newsmeter.in",
         "factcrescendo.com", "youturn.in", "newsmobile.in", "indiatoday.in",
         "snopes.com", "factcheck.afp.com"]
PAGES = 5  # up to 500 claims per site

rows = {}
for site in SITES:
    token, got = None, 0
    for _ in range(PAGES):
        p = {"key": KEY, "reviewPublisherSiteFilter": site, "pageSize": 100}
        if token:
            p["pageToken"] = token
        r = requests.get(URL, params=p, timeout=30)
        if not r.ok:
            print(site, "HTTP", r.status_code)  # never print the URL: it holds the key
            break
        body = r.json()
        for c in body.get("claims", []):
            for rv in c.get("claimReview", []):
                url, claim = rv.get("url"), c.get("text", "").strip()
                if not url or not claim:
                    continue
                i = hashlib.sha1((url + claim).encode()).hexdigest()[:10]
                rows[i] = {"id": i, "claim": claim, "title": rv.get("title", ""),
                           "date": rv.get("reviewDate", "")[:10],
                           "source": rv.get("publisher", {}).get("name") or site,
                           "claimant": c.get("claimant", ""), "claim_date": c.get("claimDate", "")[:10],
                           "rating": rv.get("textualRating", ""),
                           "url": url, "lang": rv.get("languageCode", "und").split("-")[0]}
                got += 1
        token = body.get("nextPageToken")
        if not token:
            break
        time.sleep(0.3)
    print(f"{site}: {got}")

if not rows:
    raise SystemExit("Nothing collected. Check the API key.")
Path("data").mkdir(exist_ok=True)
with open("data/corpus.jsonl", "w", encoding="utf-8") as f:
    for row in rows.values():
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
print(len(rows), "saved;", Counter(r["lang"] for r in rows.values()).most_common())
