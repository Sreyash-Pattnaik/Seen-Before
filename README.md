# Seen Before?
Cross-lingual lookup of previously fact-checked claims. It shows publishers' own ratings, never its own verdict, and generates no text.

## Run
    pip install -r requirements.txt
    cp .env.example .env      # add your keys
    python collect.py
    python search.py build
    python evaluate.py        # after filling queries.csv
    uvicorn app:app

## Every model call (only BharatGen Param 2 Embedding)
1. `search.py build`: embeds each corpus claim (kind=document).
2. `evaluate.py`: embeds each test query (kind=query).
3. `app.py` `/search`: embeds the pasted text (kind=query).

Inputs over 200 words are sent as overlapping 200-word parts.

All go through `embed.request_embeddings`. BM25 is an offline, non-AI baseline.

## Data and credit
Claim metadata from the Google Fact Check Tools API; each result credits and links its publisher. Data is not committed. Ratings are copied from publisher metadata and attributed to them.

## Evaluation
TODO: paste results/results.md. State that the test queries are hand-written and how many there are.

## Limitations
- Similar is not identical: negation and numbers can mislead.
- Covers only what was collected from the listed publishers.
- The language label is the fact-check's metadata, which may differ from the claim's language.
- Fact-check titles come from publishers and may themselves state a verdict.
