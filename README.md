# Seen Before? 🌐
### Multilingual Cross-Lingual Fact-Check Retrieval Platform

## 1. Overview

Seen Before? is a multilingual fact-check retrieval platform that helps users discover whether a claim has already been fact-checked.

Users can submit claims in their preferred language. The system uses BharatGen Param 2 Embedding to identify semantically similar fact-checks, even when the original fact-check was published in a different language.

Instead of generating new verdicts, the platform retrieves existing fact-checks and presents their original sources and evidence.

## 2. Who Is It For?

Seen Before? is designed for:
- Everyday internet users
- Students and researchers
- Journalists
- Fact-checkers
- Social media users
- Anyone who encounters potentially misleading claims in Indian languages

## 3. Key Features

- Multilingual text-based claim search.
- Cross-lingual semantic retrieval.
- BharatGen Param 2 Embedding integration.
- FAISS vector-based similarity search.
- BM25 keyword retrieval comparison.
- Similarity scores for retrieved claims.
- Existing fact-check verdicts and publisher information.
- Direct links to original fact-check sources.
- Similarity threshold for avoiding weak matches.

## 4. Technology Stack

| Component | Technology |
|---|---|
| AI Model | BharatGen Param 2 Embedding |
| Backend | Python, FastAPI |
| Vector Database/Search | FAISS |
| Keyword Retrieval | BM25 |
| Frontend | Project frontend |
| Data Storage | JSONL and JSON files |

## 5. Model Usage

BharatGen Param 2 Embedding is the only AI model used in the project.

It is used for:

1. **Corpus Embedding:** Generating vector representations of existing fact-check records.
2. **Query Embedding:** Converting user-submitted claims into vector representations.
3. **Cross-Lingual Retrieval:** Finding semantically similar fact-checks across different languages.

The system does not use LLMs, external translation models, or separate AI reranking models.

## 6. Languages Tested

The following 11 languages were tested during development:

1. English
2. Hindi
3. Telugu
4. Tamil
5. Malayalam
6. Bengali
7. Kannada
8. Marathi
9. Gujarati
10. Punjabi
11. Odia

## 7. How to Run Locally

### Clone the Repository

```bash
git clone https://github.com/Sreyash-Pattnaik/Seen-Before.git
cd Seen-Before
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file using `.env.example` and add your own BharatGen API credentials.

Never commit your actual `.env` file or API keys.

### Start the Backend

```bash
python -m uvicorn app:app --reload
```

Open the frontend using the development command configured in the project.

## 8. Results and Evaluation

The project includes an evaluation script comparing Param 2 semantic retrieval against BM25 keyword retrieval.

Initial evaluation results:

| Metric | Param 2 | BM25 |
|---|---:|---:|
| Overall Success@10 | 1.00 | 1.00 |
| Same-Language Success@10 | 1.00 | 1.00 |

**Evaluation Note:** These results are based on a very small evaluation sample. They demonstrate initial functionality and should not be interpreted as proof of production-level accuracy or general superiority over BM25.

The system also incorporates a similarity threshold to reduce weak or irrelevant matches.

## 9. Future Vision

Our vision is to make reliable fact-checking accessible across India's diverse languages.

Future plans include:
- Expanding language coverage.
- Improving cross-lingual retrieval accuracy.
- Increasing the fact-check database through trusted sources.
- Improving retrieval evaluation across different languages.
- Making reliable evidence easier to discover and share.

## 10. Credits

- **BharatGen:** For providing Param 2 Embedding.
- **Fact-check Publishers:** For the publicly available fact-check information and original evidence sources.
- **Open-Source Community:** For the libraries and tools used in development.

## 11. Security

API keys and sensitive credentials must never be committed to the public repository.

The `.env.example` file should contain only environment variable names and placeholder values.
