# Evaluation Results

## 1. Evaluation Method

Seen Before? was evaluated using predefined claims to test semantic retrieval and compare BharatGen Param 2 Embedding against traditional BM25 keyword retrieval.

The evaluation checks whether relevant fact-check records appear within the top 10 retrieved results.

## 2. Test Examples

| Test Query | Language | Expected Behaviour | Observed Result |
|---|---|---|---|
| 5G towers spread coronavirus. | English | Retrieve an existing fact-check about the claim | Relevant FACTLY fact-check retrieved |
| 5G ടവറുകൾ കൊറോണ വൈറസ് പടർത്തുന്നു. | Malayalam | Retrieve the corresponding fact-check across languages | Relevant matching results retrieved |
| Vaccines cause autism. | English | Avoid presenting an unsupported match as a confirmed result | System abstained during held-out evaluation |

## 3. Retrieval Comparison

Initial evaluation results:

| Metric | Param 2 Embedding | BM25 |
|---|---:|---:|
| Overall Success@10 | 1.00 | 1.00 |
| Same-Language Success@10 | 1.00 | 1.00 |

Evaluation sample size: 2 queries.

Both retrieval approaches achieved the same result on this small sample. Therefore, these results do not establish that either approach is generally superior.

## 4. Abstention Evaluation

The system uses a similarity threshold to avoid returning weak matches.

- Development queries used for threshold selection: 7
- Held-out queries: 5
- Balanced answer/abstain accuracy: 0.50
- Example abstention: "Vaccines cause autism." (top similarity score: 0.797)

## 5. Limitations

- The initial retrieval evaluation uses a very small test set.
- More multilingual test cases are needed.
- Larger independent datasets are required for reliable accuracy measurements.
- Similarity scores indicate semantic similarity, not factual correctness.

## 6. Conclusion

Initial testing demonstrates that the platform can retrieve previously published fact-checks and supports cross-lingual search. Further evaluation with larger, independently verified multilingual datasets is necessary to measure its reliability.
