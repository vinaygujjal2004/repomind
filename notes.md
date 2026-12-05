## Step: BM25 and hybrid search (hybrid.py)

- BM25 is keyword ranking, strong on exact names. Our tokenizer splits `app_context` and `AppContext` into `app` and `context`.
- RRF (Reciprocal Rank Fusion) fuses ranked lists using ranks only, so the incompatible scores of the two methods don't matter. The constant 60 is the standard default.
- The hybrid takes the top 20 from each method (vector and BM25), then the top 5 after fusion.
