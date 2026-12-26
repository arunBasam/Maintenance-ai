# Assumptions, trade-offs, production improvements

## Assumptions
- Complaints are in English and describe one fault each.
- The documents are self-written illustrative examples, not real manufacturer manuals.

## Trade-offs
- A plain pipeline instead of an agent framework: easier to read and test, but no multi-step planning.
- Safety keywords override the model: predictable, but "no smoke seen" is also marked High.
- SQLite and local ChromaDB: no server to set up, not suited to many concurrent writers.
- Section-based chunks suit these short documents; long PDFs would need overlap.
- The distance cut-off and the prompt reduce ungrounded answers but cannot guarantee none.
- The index is rebuilt on each start: simple, but slow for a large corpus.

## In production
- A labelled evaluation set for classification accuracy and retrieval hit rate; tune the cut-off on it.
- Human review queue for Unknown and High items.
- API service with authentication, structured logging and monitoring.
- PostgreSQL, incremental indexing, hybrid search and reranking.
