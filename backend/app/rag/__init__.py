"""Retrieval-Augmented Generation.

Future modules:

* ``embeddings.py``   — embedder abstraction (sentence-transformers, OpenAI, ...).
* ``retriever.py``    — Qdrant query builder and result normaliser.
* ``ingestion.py``    — chunk + embed + upsert pipeline.

All operations are tenant-scoped: every Qdrant collection name is suffixed
with the tenant id to provide logical isolation.
"""
